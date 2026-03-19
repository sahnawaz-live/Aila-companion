import SwiftUI
import shared

// MARK: - Pass Detail View

struct PassDetailView: View {
    let pass: WalletPass

    @StateObject private var viewModel = PassDetailViewModel()

    var body: some View {
        ScrollView {
            VStack(spacing: 0) {
                headerCard
                infoSection
                actionsSection

                if let status = viewModel.actionStatus {
                    Text(status)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .padding(.top, 12)
                }
            }
        }
        .navigationTitle("Pass Details")
        .navigationBarTitleDisplayMode(.inline)
        .background(Color(.systemGroupedBackground))
    }

    // MARK: - Header Card

    private var headerCard: some View {
        VStack(spacing: 12) {
            Image(systemName: pass.passType.iconName)
                .font(.system(size: 40))
                .foregroundStyle(.white)
                .frame(width: 72, height: 72)
                .background(.white.opacity(0.2))
                .clipShape(RoundedRectangle(cornerRadius: 16))

            Text(pass.title)
                .font(.title2)
                .fontWeight(.bold)
                .foregroundStyle(.white)
                .multilineTextAlignment(.center)

            Text(pass.issuerName)
                .font(.subheadline)
                .foregroundStyle(.white.opacity(0.8))

            StatusBadge(status: pass.status)
        }
        .padding(.vertical, 28)
        .padding(.horizontal, 20)
        .frame(maxWidth: .infinity)
        .background(
            LinearGradient(
                colors: [pass.passType.themeColor, pass.passType.themeColor.opacity(0.8)],
                startPoint: .topLeading, endPoint: .bottomTrailing
            )
        )
    }

    // MARK: - Info Section

    private var infoSection: some View {
        VStack(spacing: 0) {
            SectionHeader(title: "Information")

            VStack(spacing: 0) {
                InfoRow(label: "Type", value: pass.passType.displayName, icon: "tag.fill")
                Divider().padding(.leading, 52)
                InfoRow(label: "Status", value: pass.status.displayName, icon: "circle.fill")
                Divider().padding(.leading, 52)
                InfoRow(label: "Reference", value: pass.referenceId, icon: "number")

                if let validFrom = pass.validFrom {
                    Divider().padding(.leading, 52)
                    InfoRow(label: "Valid From", value: formatDate(validFrom), icon: "calendar")
                }

                if let validUntil = pass.validUntil {
                    Divider().padding(.leading, 52)
                    InfoRow(label: "Valid Until", value: formatDate(validUntil), icon: "calendar.badge.clock")
                }
            }
            .background(Color(.secondarySystemGroupedBackground))
            .clipShape(RoundedRectangle(cornerRadius: 12))
            .padding(.horizontal, 16)
        }
    }

    // MARK: - Actions Section

    private var actionsSection: some View {
        VStack(spacing: 0) {
            SectionHeader(title: "Actions")

            VStack(spacing: 12) {
                switch pass.passType {
                case .qrAccess, .transitTicket:
                    qrAccessActions
                case .hotelKey:
                    hotelKeyActions
                case .nfcToken:
                    nfcTokenActions
                case .bleSession:
                    bleSessionActions
                default:
                    EmptyView()
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 24)
        }
    }

    // MARK: - Action Buttons by Pass Type

    private var qrAccessActions: some View {
        NavigationLink(destination: QRDisplayView(
            referenceId: pass.referenceId,
            passTitle: pass.title
        )) {
            ActionButton(
                title: "Show QR Code",
                subtitle: "Display code for scanning",
                icon: "qrcode",
                color: .purple
            )
        }
        .buttonStyle(.plain)
    }

    private var hotelKeyActions: some View {
        VStack(spacing: 12) {
            Button {
                Task { await viewModel.fetchNfcPayload(referenceId: pass.referenceId) }
                NFCSessionManager.shared.startSession()
            } label: {
                ActionButton(
                    title: "Tap to Unlock",
                    subtitle: "Hold near the door lock",
                    icon: "wave.3.right",
                    color: .orange
                )
            }
            .buttonStyle(.plain)

            Button {
                BLEManager.shared.startScanning()
            } label: {
                ActionButton(
                    title: "Bluetooth Unlock",
                    subtitle: "Connect via Bluetooth",
                    icon: "antenna.radiowaves.left.and.right",
                    color: .cyan
                )
            }
            .buttonStyle(.plain)
        }
    }

    private var nfcTokenActions: some View {
        Button {
            NFCSessionManager.shared.startSession()
        } label: {
            ActionButton(
                title: "Ready to Tap",
                subtitle: "Hold your phone near the reader",
                icon: "wave.3.right",
                color: .green
            )
        }
        .buttonStyle(.plain)
    }

    private var bleSessionActions: some View {
        Button {
            BLEManager.shared.startScanning()
        } label: {
            ActionButton(
                title: "Connect",
                subtitle: "Establish Bluetooth connection",
                icon: "antenna.radiowaves.left.and.right",
                color: .cyan
            )
        }
        .buttonStyle(.plain)
    }

    // MARK: - Helpers

    private func formatDate(_ isoString: String) -> String {
        let isoFormatter = ISO8601DateFormatter()
        isoFormatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        if let date = isoFormatter.date(from: isoString) {
            return displayFormatter.string(from: date)
        }
        isoFormatter.formatOptions = [.withInternetDateTime]
        if let date = isoFormatter.date(from: isoString) {
            return displayFormatter.string(from: date)
        }
        return isoString
    }

    private var displayFormatter: DateFormatter {
        let f = DateFormatter()
        f.dateStyle = .medium
        f.timeStyle = .short
        return f
    }
}

// MARK: - Section Header

struct SectionHeader: View {
    let title: String

    var body: some View {
        HStack {
            Text(title.uppercased())
                .font(.footnote)
                .fontWeight(.semibold)
                .foregroundStyle(.secondary)
            Spacer()
        }
        .padding(.horizontal, 20)
        .padding(.top, 24)
        .padding(.bottom, 8)
    }
}

// MARK: - Info Row

struct InfoRow: View {
    let label: String
    let value: String
    let icon: String

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .frame(width: 28, alignment: .center)

            Text(label)
                .font(.subheadline)
                .foregroundStyle(.secondary)

            Spacer()

            Text(value)
                .font(.subheadline)
                .fontWeight(.medium)
                .multilineTextAlignment(.trailing)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
    }
}

// MARK: - Action Button

struct ActionButton: View {
    let title: String
    let subtitle: String
    let icon: String
    let color: Color

    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: icon)
                .font(.title2)
                .foregroundStyle(.white)
                .frame(width: 48, height: 48)
                .background(color)
                .clipShape(RoundedRectangle(cornerRadius: 12))

            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.body)
                    .fontWeight(.semibold)
                    .foregroundStyle(.primary)

                Text(subtitle)
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            Spacer()

            Image(systemName: "chevron.right")
                .font(.caption)
                .fontWeight(.semibold)
                .foregroundStyle(.tertiary)
        }
        .padding(14)
        .background(Color(.secondarySystemGroupedBackground))
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}
