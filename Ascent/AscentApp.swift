import SwiftUI

@main
struct AscentApp: App {
    @StateObject private var purchases = PurchaseManager()

    var body: some Scene {
        WindowGroup {
            GameView(purchases: purchases)
                .preferredColorScheme(.dark)
                .ignoresSafeArea()
                .statusBarHidden(true)
                // ascentgame:// links (App Store In-App Events) just open the game on its menu.
                .onOpenURL { _ in }
        }
    }
}
