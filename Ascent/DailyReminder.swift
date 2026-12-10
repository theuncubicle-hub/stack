import UserNotifications

/// One friendly notification a day, at 6 PM local time. The game asks for
/// permission once, after the player's third finished run.
enum DailyReminder {
    private static let id = "ascent.daily"

    static func requestAndSchedule() {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound, .badge]) { granted, _ in
            if granted { schedule() }
        }
    }

    /// Keeps the reminder in place on every launch if the player allowed it.
    static func refreshIfAllowed() {
        UNUserNotificationCenter.current().getNotificationSettings { settings in
            if settings.authorizationStatus == .authorized { schedule() }
        }
    }

    private static func schedule() {
        let center = UNUserNotificationCenter.current()
        let messages = [
            ("Your tower is waiting 🚀", "One more run? See if you can stack all the way to space."),
        ]
        let content = UNMutableNotificationContent()
        content.title = messages[0].0
        content.body = messages[0].1
        content.sound = .default
        var time = DateComponents()
        time.hour = 18
        time.minute = 0
        let trigger = UNCalendarNotificationTrigger(dateMatching: time, repeats: true)
        center.removePendingNotificationRequests(withIdentifiers: [id])
        center.add(UNNotificationRequest(identifier: id, content: content, trigger: trigger))
    }
}
