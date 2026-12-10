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
        }
    }
}
