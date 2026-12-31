import UIKit
import GoogleMobileAds
import UserMessagingPlatform
import AppTrackingTransparency
import AVFoundation

/// AdMob for ASCENT: consent, tracking prompt, a menu-only banner,
/// an interstitial between runs and a rewarded "Revive".
final class AdsManager: NSObject, FullScreenContentDelegate, AudioVideoManagerDelegate {
    static let shared = AdsManager()

    override init() {
        super.init()
        // The app owns the audio session. Left to itself, the ad SDK switches the session for
        // its video and switches it off afterwards, which silences the game's Web Audio until
        // the app is relaunched.
        Self.configureAudioSession()
        NotificationCenter.default.addObserver(self, selector: #selector(audioInterrupted(_:)),
                                               name: AVAudioSession.interruptionNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(appBecameActive),
                                               name: UIApplication.didBecomeActiveNotification, object: nil)
    }

    /// Game audio: plays alongside the player's own music and follows the Silent switch.
    static func configureAudioSession() {
        let session = AVAudioSession.sharedInstance()
        try? session.setCategory(.ambient, mode: .default, options: [.mixWithOthers])
        try? session.setActive(true)
    }

    /// Tells the game to rebuild its audio engine on a fresh, active session.
    private func restoreGameAudio() {
        Self.configureAudioSession()
        onEvent?(["type": "audioReset"])
    }

    @objc private func audioInterrupted(_ note: Notification) {
        guard let raw = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
              AVAudioSession.InterruptionType(rawValue: raw) == .ended else { return }
        DispatchQueue.main.async { self.restoreGameAudio() }
    }

    /// Also covers coming back from the App Store after tapping an ad.
    @objc private func appBecameActive() { restoreGameAudio() }

    // MARK: AudioVideoManagerDelegate (ad video audio)

    func audioVideoManagerWillPlayAudio(_ audioVideoManager: AudioVideoManager) {
        Self.configureAudioSession()
    }

    func audioVideoManagerDidStopPlayingAudio(_ audioVideoManager: AudioVideoManager) {
        DispatchQueue.main.async { self.restoreGameAudio() }
    }

    /// TestFlight and debug builds use Google's test ads, so the owner can check
    /// every ad without risking invalid-click problems. App Store builds use real ads.
    private static let useTestAds: Bool = {
        #if DEBUG
        return true
        #else
        return Bundle.main.appStoreReceiptURL?.lastPathComponent == "sandboxReceipt"
        #endif
    }()

    private enum IDs {
        // Real IDs as AdMob lists them: Ascent Revive (Rewarded), Ascent Interstitial, Ascent Menu Banner.
        static let rewarded = useTestAds ? "ca-app-pub-3940256099942544/1712485313" : "ca-app-pub-8024879537999535/1861733117"
        static let interstitial = useTestAds ? "ca-app-pub-3940256099942544/4411468910" : "ca-app-pub-8024879537999535/4197473607"
        static let banner = useTestAds ? "ca-app-pub-3940256099942544/2934735716" : "ca-app-pub-8024879537999535/3507208465"
    }

    var onEvent: (([String: Any]) -> Void)?
    var adFree = false { didSet { updateBanner() } }

    private var interstitial: InterstitialAd?
    private var rewarded: RewardedAd?
    private var banner: BannerView?
    private var bannerWanted = false
    private var bannerLoaded = false
    private var sdkStarted = false
    private var startRequested = false
    private var earnedReward = false
    /// The rewarded ad currently on screen (kept alive until it is dismissed).
    private var showingRewarded: RewardedAd?
    /// Set when the rewarded ad closed before the SDK reported the reward; a late reward still counts.
    private var rewardDismissedWaiting = false
    /// When the rewarded ad actually appeared on screen (nil until it does).
    private var rewardedShownAt: Date?
    /// Real ads don't always deliver Google's reward callback. A player who kept the video
    /// on screen this long has watched it, so the revive is granted anyway.
    private static let watchedEnough: TimeInterval = 15
    private var loadingInterstitial = false
    private var loadingRewarded = false

    // MARK: Start-up

    func start(from controller: UIViewController, then finished: @escaping () -> Void) {
        guard !startRequested else { finished(); return }
        startRequested = true
        let parameters = RequestParameters()
        ConsentInformation.shared.requestConsentInfoUpdate(with: parameters) { [weak self] _ in
            DispatchQueue.main.async {
                ConsentForm.loadAndPresentIfRequired(from: controller) { _ in
                    DispatchQueue.main.async {
                        self?.reportState()
                        self?.requestTrackingThenStart(from: controller, finished)
                    }
                }
            }
        }
        // Consent from an earlier launch lets ads start right away.
        if ConsentInformation.shared.canRequestAds { startSDK() }
    }

    private func requestTrackingThenStart(from controller: UIViewController, _ finished: @escaping () -> Void) {
        let begin = { [weak self] in
            DispatchQueue.main.async {
                self?.startSDK()
                finished()
            }
        }
        if ATTrackingManager.trackingAuthorizationStatus == .notDetermined {
            // A short delay lets the consent sheet finish closing first.
            // A short explainer first (one button, no incentive), then Apple's prompt.
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) {
                let alert = UIAlertController(
                    title: "Help keep ASCENT free",
                    message: "ASCENT is free because of ads. On the next screen, iOS asks whether ASCENT may use your activity for ads. Allowing it shows you ads that are more relevant to you. Either choice is fine — the game works the same.",
                    preferredStyle: .alert)
                alert.addAction(UIAlertAction(title: "Continue", style: .default) { _ in
                    ATTrackingManager.requestTrackingAuthorization { _ in begin() }
                })
                var top = controller
                while let next = top.presentedViewController { top = next }
                top.present(alert, animated: true)
            }
        } else {
            begin()
        }
    }

    var hasRewarded: Bool { rewarded != nil }

    /// Self-test only: start ads without the consent/tracking prompts.
    func startForSelfTest() { startSDK(force: true) }

    private func startSDK(force: Bool = false) {
        guard !sdkStarted, force || ConsentInformation.shared.canRequestAds else { return }
        sdkStarted = true
        MobileAds.shared.audioVideoManager.delegate = self
        MobileAds.shared.audioVideoManager.isAudioSessionApplicationManaged = true
        MobileAds.shared.start { [weak self] _ in
            DispatchQueue.main.async {
                self?.loadInterstitial()
                self?.loadRewarded()
                self?.updateBanner()
            }
        }
    }

    func reportState() {
        onEvent?(["type": "interstitialReady", "ready": interstitial != nil])
        onEvent?(["type": "rewardReady", "ready": rewarded != nil])
        onEvent?(["type": "privacyOptions",
                  "required": ConsentInformation.shared.privacyOptionsRequirementStatus == .required])
    }

    func showPrivacyOptions(from controller: UIViewController) {
        ConsentForm.presentPrivacyOptionsForm(from: controller) { [weak self] _ in
            DispatchQueue.main.async { self?.startSDK() }
        }
    }

    // MARK: Interstitial (between runs; skipped for Remove Ads buyers)

    func loadInterstitial() {
        guard sdkStarted, interstitial == nil, !loadingInterstitial else { return }
        loadingInterstitial = true
        InterstitialAd.load(with: IDs.interstitial, request: Request()) { [weak self] ad, _ in
            DispatchQueue.main.async {
                guard let self else { return }
                self.loadingInterstitial = false
                self.interstitial = ad
                ad?.fullScreenContentDelegate = self
                self.onEvent?(["type": "interstitialReady", "ready": ad != nil])
            }
        }
    }

    func showInterstitial(from controller: GameViewController) {
        guard !adFree, let ad = interstitial else {
            // The game is holding the next run for this ad; let it start.
            onEvent?(["type": "interstitialUnavailable"])
            loadInterstitial()
            return
        }
        interstitial = nil
        ad.present(from: controller.topPresenter())
    }

    // MARK: Rewarded revive (always optional, available to everyone)

    private func loadRewarded() {
        guard sdkStarted, rewarded == nil, !loadingRewarded else { return }
        loadingRewarded = true
        RewardedAd.load(with: IDs.rewarded, request: Request()) { [weak self] ad, _ in
            DispatchQueue.main.async {
                guard let self else { return }
                self.loadingRewarded = false
                self.rewarded = ad
                ad?.fullScreenContentDelegate = self
                self.onEvent?(["type": "rewardReady", "ready": ad != nil])
                if ad == nil {
                    DispatchQueue.main.asyncAfter(deadline: .now() + 30) { self.loadRewarded() }
                }
            }
        }
    }

    func showRewarded(from controller: GameViewController) {
        guard let ad = rewarded else {
            onEvent?(["type": "rewardUnavailable"])
            loadRewarded()
            return
        }
        rewarded = nil
        showingRewarded = ad
        earnedReward = false
        rewardDismissedWaiting = false
        // Start the watch clock now as a backup; adWillPresent resets it when the ad appears.
        // If the ad fails to present, finish() runs at once, well under the watched time.
        rewardedShownAt = Date()
        onEvent?(["type": "rewardReady", "ready": false])
        ad.present(from: controller.topPresenter()) { [weak self] in
            // The SDK can report the reward on any thread, and for some ad types
            // only after the ad has already closed. Handle both cases on main.
            DispatchQueue.main.async {
                guard let self else { return }
                if self.rewardDismissedWaiting {
                    self.rewardDismissedWaiting = false
                    self.onEvent?(["type": "rewardEarned"])
                } else {
                    self.earnedReward = true
                }
            }
        }
    }

    // MARK: Banner (main menu only)

    func attachBanner(to controller: UIViewController) {
        // Adaptive banner: full-width size that fills more often than the fixed 320×50.
        let view = BannerView(adSize: currentOrientationAnchoredAdaptiveBanner(width: UIScreen.main.bounds.width))
        view.adUnitID = IDs.banner
        view.rootViewController = controller
        view.isHidden = true
        view.translatesAutoresizingMaskIntoConstraints = false
        controller.view.addSubview(view)
        NSLayoutConstraint.activate([
            view.centerXAnchor.constraint(equalTo: controller.view.centerXAnchor),
            view.bottomAnchor.constraint(equalTo: controller.view.safeAreaLayoutGuide.bottomAnchor),
        ])
        banner = view
    }

    func setBannerWanted(_ wanted: Bool) {
        bannerWanted = wanted
        updateBanner()
    }

    private func updateBanner() {
        guard let banner else { return }
        let show = bannerWanted && !adFree && sdkStarted
        if show && !bannerLoaded {
            bannerLoaded = true
            banner.load(Request())
        }
        banner.isHidden = !show
    }

    // MARK: FullScreenContentDelegate

    func adWillPresentFullScreenContent(_ ad: FullScreenPresentingAd) {
        DispatchQueue.main.async {
            if ad is RewardedAd { self.rewardedShownAt = Date() }
            self.onEvent?(["type": "adOpen"])
        }
    }

    func adDidDismissFullScreenContent(_ ad: FullScreenPresentingAd) {
        DispatchQueue.main.async { self.finish(ad) }
    }

    func ad(_ ad: FullScreenPresentingAd, didFailToPresentFullScreenContentWithError error: Error) {
        DispatchQueue.main.async { self.finish(ad) }
    }

    private func finish(_ ad: FullScreenPresentingAd) {
        // Hand the audio session back to the game; adClosed (below) rebuilds its audio engine.
        Self.configureAudioSession()
        if ad is RewardedAd {
            showingRewarded = nil
            let watched = rewardedShownAt.map { Date().timeIntervalSince($0) } ?? 0
            rewardedShownAt = nil
            if earnedReward {
                earnedReward = false
                onEvent?(["type": "rewardEarned"])
            } else if watched >= Self.watchedEnough {
                // The video was watched; don't make the player pay for a missing callback.
                // A late callback after this is ignored (the game only revives once per crash).
                onEvent?(["type": "rewardEarned"])
            } else {
                // Give a late reward callback a moment before telling the player they missed it.
                rewardDismissedWaiting = true
                DispatchQueue.main.asyncAfter(deadline: .now() + 2.5) { [weak self] in
                    guard let self, self.rewardDismissedWaiting else { return }
                    self.rewardDismissedWaiting = false
                    self.onEvent?(["type": "rewardMissed"])
                }
            }
            loadRewarded()
        } else {
            loadInterstitial()
        }
        onEvent?(["type": "adClosed"])
    }
}
