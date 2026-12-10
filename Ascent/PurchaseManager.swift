import Foundation
import StoreKit

@MainActor
final class PurchaseManager: ObservableObject {
    // Non-consumable "Remove Ads" product in App Store Connect ($2.99).
    static let removeAdsID = "com.theuncubicle.ascent.removeads"
    @Published private(set) var adFree = false
    @Published private(set) var status = "Checking purchases…"
    /// Price from the App Store in the player's currency, e.g. "$2.99".
    @Published private(set) var displayPrice: String?
    private var listener: Task<Void, Never>?

    init() {
        listener = Task { [weak self] in
            for await result in Transaction.updates {
                guard let self else { return }
                if case .verified(let transaction) = result {
                    await self.refresh()
                    await transaction.finish()
                }
            }
        }
        Task { await refresh() }
        Task { await loadPrice() }
    }

    deinit { listener?.cancel() }

    func refresh() async {
        var entitled = false
        for await result in Transaction.currentEntitlements {
            if case .verified(let transaction) = result,
               transaction.productID == Self.removeAdsID,
               transaction.revocationDate == nil {
                entitled = true
            }
        }
        adFree = entitled
        status = entitled ? "AD-FREE ACTIVE" : "Remove Ads: one-time purchase"
    }

    func loadPrice() async {
        if let product = try? await Product.products(for: [Self.removeAdsID]).first {
            displayPrice = product.displayPrice
        }
    }

    func purchase() async {
        do {
            guard let product = try await Product.products(for: [Self.removeAdsID]).first else {
                status = "Product not configured in App Store Connect."
                return
            }
            let result = try await product.purchase()
            switch result {
            case .success(let verification):
                guard case .verified(let transaction) = verification else {
                    status = "Purchase could not be verified."
                    return
                }
                await refresh()
                await transaction.finish()
            case .pending: status = "Purchase pending approval."
            case .userCancelled: status = "Purchase cancelled."
            @unknown default: status = "Purchase status unavailable."
            }
        } catch { status = "Purchase failed: \(error.localizedDescription)" }
    }

    func restore() async {
        do {
            try await AppStore.sync()
            await refresh()
            if !adFree { status = "No existing ad-free purchase found." }
        } catch { status = "Restore failed: \(error.localizedDescription)" }
    }
}
