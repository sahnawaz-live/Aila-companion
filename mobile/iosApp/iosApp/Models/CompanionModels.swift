import Foundation
import SwiftUI
import shared

// MARK: - PassType SwiftUI Extensions

extension PassType {
    var displayName: String {
        switch self {
        case .hotelKey: return "Hotel Key"
        case .transitTicket: return "Transit Ticket"
        case .qrAccess: return "QR Access"
        case .nfcToken: return "NFC Token"
        case .bleSession: return "Bluetooth"
        default: return "Unknown"
        }
    }

    var iconName: String {
        switch self {
        case .hotelKey: return "key.fill"
        case .transitTicket: return "bus.fill"
        case .qrAccess: return "qrcode"
        case .nfcToken: return "wave.3.right"
        case .bleSession: return "antenna.radiowaves.left.and.right"
        default: return "questionmark"
        }
    }

    var themeColor: Color {
        switch self {
        case .hotelKey: return .orange
        case .transitTicket: return .blue
        case .qrAccess: return .purple
        case .nfcToken: return .green
        case .bleSession: return .cyan
        default: return .gray
        }
    }
}

// MARK: - PassStatus SwiftUI Extensions

extension PassStatus {
    var displayName: String {
        switch self {
        case .active: return "Active"
        case .expired: return "Expired"
        case .revoked: return "Revoked"
        case .used: return "Used"
        default: return "Unknown"
        }
    }

    var color: Color {
        switch self {
        case .active: return .green
        case .expired: return .red
        case .revoked: return .orange
        case .used: return .secondary
        default: return .gray
        }
    }
}
