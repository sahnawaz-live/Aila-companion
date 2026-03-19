import SwiftUI
import shared

// MARK: - Pairing View

struct PairingView: View {
    @StateObject private var viewModel = PairingViewModel()
    @State private var showUnpairConfirmation = false

    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                if viewModel.pairingState.isPaired {
                    pairedContent
                } else {
                    unpairedContent
                }

                if let message = viewModel.statusMessage {
                    statusCard(message: message, isError: viewModel.statusIsError)
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                }
            }
            .padding(24)
            .animation(.easeInOut(duration: 0.3), value: viewModel.statusMessage)
        }
        .navigationTitle("Pair Device")
        .onAppear {
            viewModel.refreshState()
        }
    }

    // MARK: - Paired State

    private var pairedContent: some View {
        VStack(spacing: 20) {
            Image(systemName: "checkmark.circle.fill")
                .font(.system(size: 72))
                .foregroundStyle(.green)

            Text("Device Paired")
                .font(.title2)
                .fontWeight(.bold)

            Text("Your device is connected to the Aila platform and ready to use.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)

            VStack(spacing: 0) {
                infoRow(label: "Device ID", value: viewModel.pairingState.deviceId ?? "Unknown")
                Divider().padding(.leading, 16)
                infoRow(label: "Platform", value: "iOS")
                Divider().padding(.leading, 16)
                infoRow(label: "Status", value: "Connected")
            }
            .background(Color(.secondarySystemGroupedBackground))
            .clipShape(RoundedRectangle(cornerRadius: 12))

            Button(role: .destructive) {
                showUnpairConfirmation = true
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "link.badge.plus")
                        .symbolRenderingMode(.monochrome)
                        .rotationEffect(.degrees(45))
                    Text("Unpair Device")
                }
                .font(.body.weight(.medium))
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
            }
            .buttonStyle(.bordered)
            .tint(.red)
            .confirmationDialog(
                "Unpair Device",
                isPresented: $showUnpairConfirmation,
                titleVisibility: .visible
            ) {
                Button("Unpair", role: .destructive) {
                    viewModel.unpairDevice()
                }
                Button("Cancel", role: .cancel) {}
            } message: {
                Text("This will disconnect your device from the Aila platform. You can pair again later.")
            }
        }
    }

    // MARK: - Not Paired State

    private var unpairedContent: some View {
        VStack(spacing: 20) {
            Image(systemName: "iphone.and.arrow.forward")
                .font(.system(size: 56))
                .foregroundStyle(Color.accentColor)

            Text("Connect to Aila")
                .font(.title2)
                .fontWeight(.bold)

            Text("Open the main Aila app, go to Settings > Companion App, and tap \"Pair Device\" to get a pairing code.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)

            VStack(alignment: .leading, spacing: 6) {
                Text("Server URL")
                    .font(.caption)
                    .fontWeight(.medium)
                    .foregroundStyle(.secondary)

                TextField("http://localhost:8000", text: $viewModel.serverUrl)
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.URL)
                    .textContentType(.URL)
                    .autocorrectionDisabled()
                    .textInputAutocapitalization(.never)
            }

            VStack(alignment: .leading, spacing: 6) {
                Text("6-Digit Pairing Code")
                    .font(.caption)
                    .fontWeight(.medium)
                    .foregroundStyle(.secondary)

                TextField("000000", text: $viewModel.pairingCode)
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.numberPad)
                    .multilineTextAlignment(.center)
                    .font(.title2.monospaced())
                    .onChange(of: viewModel.pairingCode) { newValue in
                        let filtered = newValue.filter { $0.isNumber }
                        if filtered.count > 6 {
                            viewModel.pairingCode = String(filtered.prefix(6))
                        } else if filtered != newValue {
                            viewModel.pairingCode = filtered
                        }
                    }
            }

            Button {
                Task { await viewModel.pairDevice() }
            } label: {
                HStack(spacing: 8) {
                    if viewModel.isPairing {
                        ProgressView()
                            .tint(.white)
                    }
                    Text("Pair with Code")
                        .fontWeight(.semibold)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
            }
            .buttonStyle(.borderedProminent)
            .disabled(viewModel.pairingCode.count != 6 || viewModel.isPairing)

            HStack {
                Rectangle()
                    .frame(height: 1)
                    .foregroundStyle(.quaternary)
                Text("or")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Rectangle()
                    .frame(height: 1)
                    .foregroundStyle(.quaternary)
            }

            Button {
                viewModel.statusMessage = "QR scanning will be available in a future update."
                viewModel.statusIsError = false
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: "qrcode.viewfinder")
                    Text("Scan QR Code")
                        .fontWeight(.medium)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
            }
            .buttonStyle(.bordered)
        }
    }

    // MARK: - Status Card

    private func statusCard(message: String, isError: Bool) -> some View {
        HStack(spacing: 10) {
            Image(systemName: isError ? "exclamationmark.triangle.fill" : "info.circle.fill")
                .foregroundStyle(isError ? .red : .accentColor)

            Text(message)
                .font(.subheadline)
                .multilineTextAlignment(.leading)

            Spacer()
        }
        .padding(14)
        .background(
            (isError ? Color.red : Color.accentColor).opacity(0.1)
        )
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    // MARK: - Info Row Helper

    private func infoRow(label: String, value: String) -> some View {
        HStack {
            Text(label)
                .font(.subheadline)
                .foregroundStyle(.secondary)
            Spacer()
            Text(value)
                .font(.subheadline)
                .fontWeight(.medium)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
    }
}

#Preview("Not Paired") {
    NavigationStack {
        PairingView()
    }
}
