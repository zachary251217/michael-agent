// Michael 的訊息收集器（只讀）：把 iPhone 同步到這台 Mac 的訊息存進 ~/michael-data/messages.sqlite。
// 來源：1) 「訊息」App 的 chat.db（iMessage／簡訊全文）  2) 通知中心紀錄（社群 App 的通知預覽，讀得到才收）
// 這兩個來源受「完整磁碟取用權限」保護，權限只開給這支程式；Michael 只讀 messages.sqlite，不需要權限。
// 不修改任何來源資料、不回覆、不發送。
// 用法：michael-msgreader check     各來源能不能讀（不印內容）
//       michael-msgreader collect   收集新訊息（第一次回溯 7 天）
import Foundation
import SQLite3

let home = FileManager.default.homeDirectoryForCurrentUser.path
let storePath = home + "/michael-data/messages.sqlite"
let chatDB = home + "/Library/Messages/chat.db"
let SQLITE_TRANSIENT = unsafeBitCast(-1, to: sqlite3_destructor_type.self)

// 社群與通訊類 App（iPhone 轉來的通知用 iOS 的 bundle id，Mac 版 App 用 Mac 的）
let socialApps: [String: String] = [
    "jp.naver.line": "LINE", "jp.naver.line.mac": "LINE",
    "com.tencent.xin": "微信", "com.tencent.xinWeChat": "微信",
    "com.burbn.instagram": "Instagram", "com.burbn.barcelona": "Threads",
    "com.facebook.Facebook": "Facebook", "com.facebook.Messenger": "Messenger",
    "net.whatsapp.WhatsApp": "WhatsApp", "desktop.WhatsApp": "WhatsApp",
    "ph.telegra.Telegraph": "Telegram", "ru.keepcoder.Telegram": "Telegram",
    "com.atebits.Tweetie2": "X", "com.hammerandchisel.discord": "Discord",
    "com.toyopagroup.picaboo": "Snapchat", "com.zhiliaoapp.musically": "TikTok",
    "org.whispersystems.signal": "Signal", "com.iwilab.KakaoTalk": "KakaoTalk",
    "com.dcard.app.Dcard": "Dcard", "com.apple.MobileSMS": "訊息",
]

func open(_ path: String, readonly: Bool) -> OpaquePointer? {
    var db: OpaquePointer?
    let flags = readonly ? SQLITE_OPEN_READONLY : (SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE)
    let uri = readonly ? "file:\(path)?mode=ro" : path
    if sqlite3_open_v2(uri, &db, flags | SQLITE_OPEN_URI, nil) != SQLITE_OK { sqlite3_close(db); return nil }
    // 開檔成功不代表有權限，實際查一次才算數
    if sqlite3_exec(db, "select count(*) from sqlite_master", nil, nil, nil) != SQLITE_OK { sqlite3_close(db); return nil }
    return db
}

func exec(_ db: OpaquePointer?, _ sql: String) { sqlite3_exec(db, sql, nil, nil, nil) }

func query(_ db: OpaquePointer?, _ sql: String, _ args: [Any] = [], _ row: (OpaquePointer) -> Void) {
    var st: OpaquePointer?
    guard sqlite3_prepare_v2(db, sql, -1, &st, nil) == SQLITE_OK, let s = st else { return }
    for (i, a) in args.enumerated() {
        if let v = a as? Int64 { sqlite3_bind_int64(s, Int32(i + 1), v) }
        else if let v = a as? Int { sqlite3_bind_int64(s, Int32(i + 1), Int64(v)) }
        else if let v = a as? String { sqlite3_bind_text(s, Int32(i + 1), v, -1, SQLITE_TRANSIENT) }
        else { sqlite3_bind_null(s, Int32(i + 1)) }
    }
    while sqlite3_step(s) == SQLITE_ROW { row(s) }
    sqlite3_finalize(s)
}

func text(_ s: OpaquePointer, _ i: Int32) -> String? {
    guard let c = sqlite3_column_text(s, i) else { return nil }
    return String(cString: c)
}

func blob(_ s: OpaquePointer, _ i: Int32) -> Data? {
    guard let p = sqlite3_column_blob(s, i) else { return nil }
    return Data(bytes: p, count: Int(sqlite3_column_bytes(s, i)))
}

let isoFmt: DateFormatter = {
    let f = DateFormatter()
    f.locale = Locale(identifier: "en_US_POSIX")
    f.timeZone = TimeZone(identifier: "Asia/Taipei")
    f.dateFormat = "yyyy-MM-dd'T'HH:mm:ssXXX"
    return f
}()

// Apple 的時間從 2001-01-01 起算；chat.db 新版用奈秒
func appleDate(_ v: Double) -> Date { Date(timeIntervalSinceReferenceDate: v > 1e12 ? v / 1e9 : v) }

// 新版 macOS 的訊息文字常放在 attributedBody（typedstream 封存的 NSAttributedString）
func decodeAttributed(_ data: Data?) -> String? {
    guard let d = data, !d.isEmpty else { return nil }
    return (NSUnarchiver(forReadingWith: d)?.decodeObject() as? NSAttributedString)?.string
}

func notificationDBs() -> [String] {
    let roots = [home + "/Library/Group Containers/group.com.apple.usernoted",
                 home + "/Library/Group Containers/group.com.apple.UserNotifications",
                 (ProcessInfo.processInfo.environment["TMPDIR"] ?? "").replacingOccurrences(of: "/T/", with: "/0/") + "com.apple.notificationcenter"]
    var found: [String] = []
    for r in roots {
        guard let e = FileManager.default.enumerator(atPath: r) else { continue }
        while let p = e.nextObject() as? String {
            if p.hasSuffix("db2/db") { found.append(r + "/" + p) }
        }
    }
    return found
}

func openStore() -> OpaquePointer? {
    guard let db = open(storePath, readonly: false) else { return nil }
    exec(db, """
        create table if not exists messages(id integer primary key, src_id text unique, source text, app text,
          sender text, chat text, from_me integer, text text, ts text);
        create index if not exists messages_ts on messages(ts);
        create table if not exists state(key text primary key, value text);
        """)
    return db
}

func getState(_ db: OpaquePointer?, _ key: String) -> Int64? {
    var v: Int64?
    query(db, "select value from state where key = ?", [key]) { s in v = Int64(text(s, 0) ?? "") }
    return v
}

func setState(_ db: OpaquePointer?, _ key: String, _ value: Int64) {
    query(db, "insert or replace into state(key, value) values(?, ?)", [key, String(value)]) { _ in }
}

func insert(_ db: OpaquePointer?, _ f: [Any]) -> Bool {
    var st: OpaquePointer?
    sqlite3_prepare_v2(db, "insert or ignore into messages(src_id, source, app, sender, chat, from_me, text, ts) values(?,?,?,?,?,?,?,?)", -1, &st, nil)
    for (i, a) in f.enumerated() {
        if let v = a as? Int { sqlite3_bind_int64(st, Int32(i + 1), Int64(v)) }
        else if let v = a as? String { sqlite3_bind_text(st, Int32(i + 1), v, -1, SQLITE_TRANSIENT) }
        else { sqlite3_bind_null(st, Int32(i + 1)) }
    }
    let ok = sqlite3_step(st) == SQLITE_DONE && sqlite3_changes(db) > 0
    sqlite3_finalize(st)
    return ok
}

func collectMessages(_ store: OpaquePointer?) -> String {
    guard let src = open(chatDB, readonly: true) else { return "訊息 App：讀不到（需要完整磁碟取用權限）" }
    defer { sqlite3_close(src) }
    var last = getState(store, "chat_rowid")
    if last == nil {   // 第一次：從 7 天前開始
        let since = Int64((Date().timeIntervalSinceReferenceDate - 7 * 86400) * 1e9)
        query(src, "select coalesce(max(ROWID), 0) from message where date < ?", [since]) { s in last = sqlite3_column_int64(s, 0) }
    }
    var maxID = last ?? 0, added = 0
    query(src, """
        select m.ROWID, m.date, m.is_from_me, m.service, m.text, m.attributedBody, h.id,
               coalesce(nullif(c.display_name, ''), c.chat_identifier)
        from message m left join handle h on m.handle_id = h.ROWID
        left join chat_message_join cmj on cmj.message_id = m.ROWID left join chat c on c.ROWID = cmj.chat_id
        where m.ROWID > ? order by m.ROWID limit 5000
        """, [maxID]) { s in
        let id = sqlite3_column_int64(s, 0)
        maxID = max(maxID, id)
        guard let body = text(s, 4) ?? decodeAttributed(blob(s, 5)), !body.isEmpty else { return }
        let service = text(s, 3) ?? ""
        if insert(store, ["chat:\(id)", service == "SMS" ? "sms" : "imessage", "訊息", text(s, 6) ?? "", text(s, 7) ?? "",
                          Int(sqlite3_column_int(s, 2)), body, isoFmt.string(from: appleDate(sqlite3_column_double(s, 1)))]) { added += 1 }
    }
    setState(store, "chat_rowid", maxID)
    return "訊息 App：新增 \(added) 則"
}

func collectNotifications(_ store: OpaquePointer?) -> String {
    let paths = notificationDBs()
    guard let path = paths.first, let src = open(path, readonly: true) else { return "通知中心：讀不到（macOS 鎖住或沒有權限）" }
    defer { sqlite3_close(src) }
    var maxID = getState(store, "notif_rec_id") ?? 0, added = 0
    query(src, "select r.rec_id, a.identifier, r.data, r.delivered_date from record r join app a on a.app_id = r.app_id where r.rec_id > ? order by r.rec_id", [maxID]) { s in
        let id = sqlite3_column_int64(s, 0)
        maxID = max(maxID, id)
        let bundle = text(s, 1) ?? ""
        guard let app = socialApps[bundle], let d = blob(s, 2),
              let plist = try? PropertyListSerialization.propertyList(from: d, format: nil) as? [String: Any],
              let req = plist["req"] as? [String: Any] else { return }
        let title = req["titl"] as? String ?? "", sub = req["subt"] as? String ?? "", body = req["body"] as? String ?? ""
        guard !body.isEmpty || !title.isEmpty else { return }
        if insert(store, ["notif:\(id)", "notification", app, title, sub, 0, body, isoFmt.string(from: appleDate(sqlite3_column_double(s, 3)))]) { added += 1 }
    }
    setState(store, "notif_rec_id", maxID)
    return "通知中心（\(path.components(separatedBy: "/Group Containers/").last ?? path)）：新增 \(added) 則"
}

let cmd = CommandLine.arguments.dropFirst().first ?? "check"
switch cmd {
case "check":
    print("訊息 App（chat.db）：" + (open(chatDB, readonly: true) != nil ? "可讀" : "讀不到"))
    let paths = notificationDBs()
    if paths.isEmpty { print("通知中心：找不到資料庫（可能被 macOS 鎖住，或沒有權限列出資料夾）") }
    for p in paths { print("通知中心 \(p)：" + (open(p, readonly: true) != nil ? "可讀" : "讀不到")) }
case "collect":
    guard let store = openStore() else { print("無法建立 \(storePath)"); exit(1) }
    defer { sqlite3_close(store) }
    print(isoFmt.string(from: Date()) + "　" + collectMessages(store) + "；" + collectNotifications(store))
default:
    print("用法：michael-msgreader check | collect")
    exit(2)
}
