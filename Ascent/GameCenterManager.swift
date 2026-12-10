import GameKit
import UIKit

/// Game Center sign-in and the global high-score leaderboard.
final class GameCenterManager: NSObject, GKGameCenterControllerDelegate {
    static let shared = GameCenterManager()
    static let leaderboardID = "ascent.highscore"

    private var pendingBest = 0

    func authenticate(presenter: @escaping () -> UIViewController?) {
        GKLocalPlayer.local.authenticateHandler = { [weak self] signIn, _ in
            if let signIn, let host = presenter() {
                var top = host
                while let next = top.presentedViewController { top = next }
                top.present(signIn, animated: true)
            } else if GKLocalPlayer.local.isAuthenticated, let self, self.pendingBest > 0 {
                self.submit(score: self.pendingBest)
            }
        }
    }

    func submit(score: Int) {
        guard score > 0 else { return }
        guard GKLocalPlayer.local.isAuthenticated else {
            pendingBest = max(pendingBest, score)
            return
        }
        GKLeaderboard.submitScore(score, context: 0, player: GKLocalPlayer.local,
                                  leaderboardIDs: [Self.leaderboardID]) { _ in }
    }

    /// Returns false when the player isn't signed in to Game Center.
    func showLeaderboard(from controller: GameViewController) -> Bool {
        guard GKLocalPlayer.local.isAuthenticated else { return false }
        let board = GKGameCenterViewController(leaderboardID: Self.leaderboardID,
                                               playerScope: .global, timeScope: .allTime)
        board.gameCenterDelegate = self
        controller.topPresenter().present(board, animated: true)
        return true
    }

    func gameCenterViewControllerDidFinish(_ gameCenterViewController: GKGameCenterViewController) {
        gameCenterViewController.dismiss(animated: true)
    }
}
