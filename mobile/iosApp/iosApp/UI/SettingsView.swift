import SwiftUI
import shared

// MARK: - Settings View

struct SettingsView: View {
    @EnvironmentObject private var bleManager: BLEManager

    private let helper = KoinHelper()

    private var storage: TokenStorage { helper.getTokenStorage() }
    private var isPaired: Bool { storage.getDeviceToken() != nil }
    private var deviceId: String { storage.getDeviceId() ?? "Not available" }

    var body: some View {
        List {
            connectionSection
            deviceInfoSection
            featuresSection
            appInfoSection
        }
        .listStyle(.insetGrouped)
        .navigationTitle("Settings")
    }

    // MARK: - Connection Status

    private var connectionSection: some View {
        Section {
            HStack(spacing: 12) {
                Image(systemName: isPaired ? "checkmark.circle.fill" : "xmark.circle.fill")
                    .font(.title2)
                    .foregroundStyle(isPaired ? .green : .red)

                VStack(alignment: .leading, spacing: 2) {
                    Text(isPaired ? "Connected" : "Not Connected")
                        .font(.body)
                        .fontWeight(.medium)

                    Text(isPaired
                         ? "Your device is paired with the Aila platform."
                         : "Go to the Pair tab to connect your device.")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
            .padding(.vertical, 4)
        } header: {
            Text("Connection")
        }
    }

    // MARK: - Device Info

    private var deviceInfoSection: some View {
        Section {
            SettingsRow(label: "Device ID", value: isPaired ? deviceId : "Not paired")
            SettingsRow(label: "Platform", value: "iOS")
            SettingsRow(label: "Device Name", value: UIDevice.current.name)
            SettingsRow(label: "iOS Version", value: UIDevice.current.systemVersion)
            if let serverUrl = storage.getBaseUrl() {
                SettingsRow(label: "Server", value: serverUrl)
            }
        } header: {
            Text("Device Information")
        }
    }

    // MARK: - Features

    private var featuresSection: some View {
        Section {
            FeatureRow(
                icon: "wave.3.right",
                iconColor: .green,
                title: "NFC",
                description: "Tap-to-unlock for hotel keys and NFC tokens"
            )
            FeatureRow(
                icon: "antenna.radiowaves.left.and.right",
                iconColor: .cyan,
                title: "Bluetooth",
                description: "Proximity-based access via Bluetooth Low Energy"
            )
            FeatureRow(
                icon: "qrcode",
                iconColor: .purple,
                title: "QR Codes",
                description: "Dynamic QR codes for access control and transit"
            )
        } header: {
            Text("Supported Features")
        }
    }

    // MARK: - App Info

    private var appInfoSection: some View {
        Section {
            SettingsRow(label: "Version", value: "0.1.0")
            SettingsRow(label: "Build", value: "1")

            HStack {
                Spacer()
                VStack(spacing: 4) {
                    Text("Aila Companion")
                        .font(.footnote)
                        .fontWeight(.medium)
                    Text("Secure mobile access platform")
                        .font(.caption2)
                        .foregroundStyle(.tertiary)
                }
                Spacer()
            }
            .padding(.vertical, 4)
            .listRowBackground(Color.clear)
        } header: {
            Text("About")
        }
    }
}

// MARK: - Settings Row

private struct SettingsRow: View {
    let label: String
    let value: String

    var body: some View {
        HStack {
            Text(label)
                .foregroundStyle(.secondary)
            Spacer()
            Text(value)
                .font(.subheadline)
                .fontWeight(.medium)
                .lineLimit(1)
                .truncationMode(.middle)
        }
    }
}

// MARK: - Feature Row

private struct FeatureRow: View {
    let icon: String
    let iconColor: Color
    let title: String
    let description: String

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .font(.body)
                .foregroundStyle(.white)
                .frame(width: 32, height: 32)
                .background(iconColor)
                .clipShape(RoundedRectangle(cornerRadius: 7))

            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.body)

                Text(description)
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.vertical, 2)
    }
}

#Preview {
    NavigationStack {
        SettingsView()
            .environmentObject(BLEManager())
    }
}
