import SwiftUI
import WebKit
import UIKit
import Combine
import UserNotifications
import StoreKit

/// Hosts the ASCENT game (bundled HTML) and connects it to native ads,
/// purchases, Game Center, sharing and on-device save backup.
struct GameView: UIViewControllerRepresentable {
    @ObservedObject var purchases: PurchaseManager

    func makeUIViewController(context: Context) -> GameViewController {
        GameViewController(purchases: purchases)
    }

    func updateUIViewController(_ controller: GameViewController, context: Context) {}
}

final class GameViewController: UIViewController, WKScriptMessageHandler, WKNavigationDelegate {
    private let purchases: PurchaseManager
    private var webView: WKWebView!
    private var cancellables = Set<AnyCancellable>()
    private var lastEntitlement: Bool?
    private var servicesStarted = false
    private static let saveKey = "ascentSaveBackup"
    /// TestFlight installs carry a sandbox receipt; App Store installs don't.
    private static let isTestBuild = Bundle.main.appStoreReceiptURL?.lastPathComponent == "sandboxReceipt"
    /// Kept ready so a tap's vibration fires with the tap instead of a beat later.
    private let impacts: [String: UIImpactFeedbackGenerator] = [
        "light": UIImpactFeedbackGenerator(style: .light), "medium": UIImpactFeedbackGenerator(style: .medium),
        "heavy": UIImpactFeedbackGenerator(style: .heavy), "soft": UIImpactFeedbackGenerator(style: .soft),
        "rigid": UIImpactFeedbackGenerator(style: .rigid)]
    private let notice = UINotificationFeedbackGenerator()
    private var playing = false

    init(purchases: PurchaseManager) {
        self.purchases = purchases
        super.init(nibName: nil, bundle: nil)
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    /// During a run, taps near the bottom edge go to the game instead of waiting on the Home gesture.
    override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { playing ? .bottom : [] }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 7/255, green: 20/255, blue: 38/255, alpha: 1)

        let controller = WKUserContentController()
        controller.add(WeakHandler(self), name: "game")
        controller.add(WeakHandler(self), name: "gameSave")
        controller.addUserScript(WKUserScript(source: Self.saveScript(),
                                              injectionTime: .atDocumentStart,
                                              forMainFrameOnly: true))
        // TestFlight builds get the hidden test tools (zone shortcuts). App Store builds never do.
        if Self.isTestBuild {
            controller.addUserScript(WKUserScript(source: "window.ASCENT_TESTFLIGHT = true;",
                                                  injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }
        Task { @MainActor [weak self] in
            guard !Self.isTestBuild, case .verified(let t)? = try? await AppTransaction.shared,
                  t.environment == .sandbox || t.environment == .xcode else { return }
            try? await Task.sleep(nanoseconds: 1_500_000_000)
            self?.send(["type": "testTools"])
        }
        let config = WKWebViewConfiguration()
        config.userContentController = controller
        config.defaultWebpagePreferences.allowsContentJavaScript = true
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []

        webView = WKWebView(frame: .zero, configuration: config)
        webView.isOpaque = false
        webView.backgroundColor = view.backgroundColor
        webView.scrollView.isScrollEnabled = false
        webView.scrollView.bounces = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.navigationDelegate = self
        webView.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(webView)
        NSLayoutConstraint.activate([
            webView.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            webView.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            webView.topAnchor.constraint(equalTo: view.topAnchor),
            webView.bottomAnchor.constraint(equalTo: view.bottomAnchor),
        ])

        if let url = Bundle.main.url(forResource: "index", withExtension: "html") {
            webView.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        }

        AdsManager.shared.onEvent = { [weak self] event in self?.send(event) }
        AdsManager.shared.attachBanner(to: self)

        purchases.$adFree
            .receive(on: DispatchQueue.main)
            .sink { [weak self] adFree in
                AdsManager.shared.adFree = adFree
                self?.sendEntitlement()
            }
            .store(in: &cancellables)

        purchases.$displayPrice
            .receive(on: DispatchQueue.main)
            .sink { [weak self] price in
                if let price { self?.send(["type": "price", "price": price]) }
            }
            .store(in: &cancellables)
        DailyReminder.refreshIfAllowed()
        impacts.values.forEach { $0.prepare() }
        // A call, Control Center or the app switcher mid-run pauses the game.
        NotificationCenter.default.addObserver(self, selector: #selector(willResignActive),
                                               name: UIApplication.willResignActiveNotification, object: nil)
    }

    @objc private func willResignActive() {
        guard playing, presentedViewController == nil else { return }
        send(["type": "pause"])
    }

    /// iOS can end the game's web process to free memory while the app is in the background.
    /// Reload it, so the player never comes back to a blank screen.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        playing = false
        webView.reload()
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        guard !servicesStarted else { return }
        servicesStarted = true
        // Consent (and the tracking prompt) first, then ads, then Game Center sign-in,
        // so two system sheets never try to appear at the same time.
        AdsManager.shared.start(from: self) { [weak self] in
            GameCenterManager.shared.authenticate { self }
        }
    }

    // MARK: Save backup
    /// Mirrors the game's web storage into UserDefaults, and restores it if iOS
    /// ever clears the web view's storage. Progress then survives that case.
    private static func saveScript() -> String {
        let saved = UserDefaults.standard.string(forKey: saveKey) ?? "null"
        return """
        (function(){
          var saved = \(saved);
          try { if (saved && typeof saved === 'object') {
            for (var k in saved) { if (localStorage.getItem(k) === null) localStorage.setItem(k, saved[k]); }
          } } catch (e) {}
          var set = Storage.prototype.setItem, rem = Storage.prototype.removeItem, timer = null;
          function snapshot(){ timer = null; try { var o = {};
            for (var i = 0; i < localStorage.length; i++) { var key = localStorage.key(i); o[key] = localStorage.getItem(key); }
            window.webkit.messageHandlers.gameSave.postMessage(JSON.stringify(o)); } catch (e) {} }
          function later(){ if (!timer) timer = setTimeout(snapshot, 400); }
          Storage.prototype.setItem = function(k, v){ set.call(this, k, v); later(); };
          Storage.prototype.removeItem = function(k){ rem.call(this, k); later(); };
        })();
        """
    }

    // MARK: Native -> game
    private func sendEntitlement() {
        let current = purchases.adFree
        guard lastEntitlement != current else { return }
        lastEntitlement = current
        send(["type": "entitlement", "adFree": current])
    }

    func send(_ data: [String: Any]) {
        guard let json = try? JSONSerialization.data(withJSONObject: data),
              let value = String(data: json, encoding: .utf8) else { return }
        webView?.evaluateJavaScript("window.nativeEvent && window.nativeEvent(\(value));", completionHandler: nil)
    }

    // MARK: Game -> native
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        if message.name == "gameSave" {
            if let json = message.body as? String, json.count < 2_000_000 {
                UserDefaults.standard.set(json, forKey: Self.saveKey)
            }
            return
        }
        guard let data = message.body as? [String: Any], let type = data["type"] as? String else { return }
        switch type {
        case "ready":
            lastEntitlement = nil
            sendEntitlement()
            AdsManager.shared.reportState()
            if let price = purchases.displayPrice { send(["type": "price", "price": price]) }
        case "haptic":
            let style = data["style"] as? String ?? "light"
            if style == "success" {
                notice.notificationOccurred(.success); notice.prepare()
            } else if let generator = impacts[style] ?? impacts["light"] {
                generator.impactOccurred(); generator.prepare()
            }
        case "playing":
            playing = data["on"] as? Bool ?? false
            setNeedsUpdateOfScreenEdgesDeferringSystemGestures()
        case "purchaseRemoveAds":
            Task { @MainActor in
                await purchases.purchase()
                self.send(["type": "purchaseStatus", "message": purchases.status])
                self.sendEntitlement()
            }
        case "restorePurchases":
            Task { @MainActor in
                await purchases.restore()
                self.send(["type": "purchaseStatus", "message": purchases.status])
                self.sendEntitlement()
            }
        case "loadInterstitial":
            AdsManager.shared.loadInterstitial()
        case "showInterstitial":
            AdsManager.shared.showInterstitial(from: self)
        case "showRewarded":
            AdsManager.shared.showRewarded(from: self)
        case "bannerVisible":
            AdsManager.shared.setBannerWanted(data["visible"] as? Bool ?? false)
        case "privacyOptions":
            AdsManager.shared.showPrivacyOptions(from: self)
        case "submitScore":
            if let score = data["score"] as? Int { GameCenterManager.shared.submit(score: score) }
        case "showLeaderboard":
            if !GameCenterManager.shared.showLeaderboard(from: self) {
                send(["type": "toast", "message": "SIGN IN TO GAME CENTER IN SETTINGS"])
            }
        case "shareImage":
            share(dataURL: data["dataUrl"] as? String, text: data["text"] as? String)
        case "enableReminder":
            DailyReminder.requestAndSchedule()
        case "copyText":
            UIPasteboard.general.string = data["text"] as? String
        case "requestReview":
            // Apple decides whether the prompt actually appears (at most 3 times a year).
            if presentedViewController == nil, let scene = view.window?.windowScene {
                AppStore.requestReview(in: scene)
            }
        default:
            break
        }
    }

    /// Web links (such as the privacy policy) open in Safari instead of replacing the game.
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        if let url = navigationAction.request.url, ["http", "https"].contains(url.scheme?.lowercased() ?? "") {
            UIApplication.shared.open(url)
            decisionHandler(.cancel)
            return
        }
        decisionHandler(.allow)
    }

    private func share(dataURL: String?, text: String?) {
        var items: [Any] = []
        if let dataURL, let comma = dataURL.firstIndex(of: ","),
           let bytes = Data(base64Encoded: String(dataURL[dataURL.index(after: comma)...])),
           let image = UIImage(data: bytes) {
            items.append(image)
        }
        if let text, !text.isEmpty { items.append(text) }
        guard !items.isEmpty else { return }
        let sheet = UIActivityViewController(activityItems: items, applicationActivities: nil)
        sheet.completionWithItemsHandler = { [weak self] _, completed, _, _ in
            self?.send(["type": "shareDone", "completed": completed])
        }
        sheet.popoverPresentationController?.sourceView = view
        sheet.popoverPresentationController?.sourceRect = CGRect(x: view.bounds.midX, y: view.bounds.midY, width: 1, height: 1)
        topPresenter().present(sheet, animated: true)
    }

    func topPresenter() -> UIViewController {
        var top: UIViewController = self
        while let next = top.presentedViewController { top = next }
        return top
    }
}

/// Prevents WKUserContentController from keeping the controller alive forever.
private final class WeakHandler: NSObject, WKScriptMessageHandler {
    weak var target: WKScriptMessageHandler?
    init(_ target: WKScriptMessageHandler) { self.target = target }
    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        target?.userContentController(controller, didReceive: message)
    }
}
