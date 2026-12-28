import AppKit
import ApplicationServices
import SystemConfiguration

func attribute(_ element: AXUIElement, _ name: String) -> CFTypeRef? {
    var value: CFTypeRef?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}
func text(_ element: AXUIElement, _ name: String) -> String {
    attribute(element, name) as? String ?? ""
}
func children(_ element: AXUIElement) -> [AXUIElement] {
    attribute(element, kAXChildrenAttribute) as? [AXUIElement] ?? []
}
let apps = NSWorkspace.shared.runningApplications
let ivanti = apps.first { $0.bundleIdentifier == "net.pulsesecure.Pulse-Secure" }
var exactProfile = false
var noActiveConnections = false
var profileDisconnectAvailable = false
var profileConnectAvailable = false
var connectAvailable = false
var disconnectAvailable = false
var exitAvailable = false
var trayFound = false
let trusted = AXIsProcessTrusted()
let hostedTraySupported = ProcessInfo.processInfo.operatingSystemVersion.majorVersion >= 27

func statusButton(_ app: NSRunningApplication) -> AXUIElement? {
    guard let agent = NSRunningApplication.runningApplications(withBundleIdentifier: "com.apple.MenuBarAgent").first else { return nil }
    let host = AXUIElementCreateApplication(agent.processIdentifier)
    AXUIElementSetMessagingTimeout(host, 0.5)
    func find(_ element: AXUIElement, depth: Int) -> [AXUIElement] {
        var owner: pid_t = 0
        if text(element, kAXRoleAttribute) == kAXButtonRole,
           AXUIElementGetPid(element, &owner) == .success, owner == app.processIdentifier,
           attribute(element, kAXEnabledAttribute) as? Bool == true {
            return [element]
        }
        guard depth > 0 else { return [] }
        return children(element).flatMap { find($0, depth: depth - 1) }
    }
    let windows = attribute(host, kAXWindowsAttribute) as? [AXUIElement] ?? []
    let buttons = windows.flatMap { find($0, depth: 5) }
    return buttons.count == 1 ? buttons.first : nil
}
if let app = ivanti {
    let root = AXUIElementCreateApplication(app.processIdentifier)
    AXUIElementSetMessagingTimeout(root, 0.5)
    // Read only the Ivanti status menu. Do not enumerate unrelated menu contents
    // or read editable fields, user names, passwords, OTPs, URLs, or values.
    func findStatusMenus(_ element: AXUIElement, _ depth: Int) -> [AXUIElement] {
        if text(element, kAXRoleAttribute) == "AXMenu" {
            return text(element, kAXDescriptionAttribute) == "Pulse Tray Menu" ? [element] : []
        }
        if depth >= 3 { return [] }
        return children(element).flatMap { findStatusMenus($0, depth + 1) }
    }
    var menus = findStatusMenus(root, 0)
    var opened = false
    if menus.isEmpty, trusted, hostedTraySupported, CommandLine.arguments.contains("--hosted-tray"),
       let button = statusButton(app) {
        // The status item is hosted by MenuBarAgent. The menu appears in the
        // Ivanti tree only while open, even if AXPress reports a timeout.
        AXUIElementSetMessagingTimeout(button, 0.5)
        _ = AXUIElementPerformAction(button, kAXPressAction as CFString)
        opened = true
        for _ in 0..<12 {
            menus = findStatusMenus(root, 0)
            if menus.contains(where: { !children($0).isEmpty }) { break }
            Thread.sleep(forTimeInterval: 0.1)
        }
    }
    defer {
        if opened {
            for menu in menus { _ = AXUIElementPerformAction(menu, kAXCancelAction as CFString) }
        }
    }
    for node in menus {
        trayFound = true
        func statusItems(_ element: AXUIElement, _ depth: Int) -> [AXUIElement] {
            if depth >= 4 { return [] }
            return children(element).flatMap { [$0] + statusItems($0, depth + 1) }
        }
        for item in statusItems(node, 0) {
            let title = text(item, kAXTitleAttribute)
            exactProfile = exactProfile || title == "SA (kvpn.kaist.ac.kr)"
            noActiveConnections = noActiveConnections || title.lowercased().contains("no active connections")
            if title == "SA (kvpn.kaist.ac.kr)" {
                for action in statusItems(item, 0) {
                    let enabled = attribute(action, kAXEnabledAttribute) as? Bool ?? false
                    profileDisconnectAvailable = profileDisconnectAvailable || (enabled && text(action, kAXTitleAttribute) == "Disconnect")
                    profileConnectAvailable = profileConnectAvailable || (enabled && text(action, kAXTitleAttribute) == "Connect")
                }
            }
            connectAvailable = connectAvailable || title == "Connect"
            disconnectAvailable = disconnectAvailable || title == "Disconnect"
            exitAvailable = exitAvailable || title == "Exit"
        }
    }
}
// Ivanti publishes this service through macOS. Match the KAIST DNS domain
// as well as the interface route and SSH target in the caller.
let pulseService = "State:/Network/Service/net.pulsesecure.pulse.nc.main"
let pulseIPv4 = SCDynamicStoreCopyValue(nil, (pulseService + "/IPv4") as CFString) as? [String: Any]
let pulseDNS = SCDynamicStoreCopyValue(nil, (pulseService + "/DNS") as CFString) as? [String: Any]
let pulseNetworkUp = (pulseIPv4?["Addresses"] as? [String])?.isEmpty == false
let pulseSearchDomains = pulseDNS?["SearchDomains"] as? [String] ?? []
let pulseKaistNetwork = pulseNetworkUp && pulseSearchDomains.contains { $0.lowercased() == "kaist.ac.kr" }
let state: [String: Any] = [
    "axTrusted": trusted,
    "pulseNetworkUp": pulseNetworkUp,
    "pulseKaistNetwork": pulseKaistNetwork,
    "hostedTraySupported": hostedTraySupported,
    "ivantiPid": ivanti?.processIdentifier ?? 0,
    "ivantiRunning": ivanti != nil,
    "trayObserved": trayFound,
    "exactProfile": exactProfile,
    "noActiveConnections": noActiveConnections,
    "profileDisconnectAvailable": profileDisconnectAvailable,
    "profileConnectAvailable": profileConnectAvailable,
    "connectAvailable": connectAvailable,
    "disconnectAvailable": disconnectAvailable,
    "exitAvailable": exitAvailable
]
let data = try JSONSerialization.data(withJSONObject: state, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
