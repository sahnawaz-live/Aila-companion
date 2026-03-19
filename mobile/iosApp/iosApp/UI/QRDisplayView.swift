import SwiftUI
import CoreImage.CIFilterBuiltins
import shared

// MARK: - QR Display View

struct QRDisplayView: View {
    let referenceId: String
    let passTitle: String

    @StateObject private var viewModel: QRDisplayViewModel

    @Environment(\.dismiss) private var dismiss

    private let timer = Timer.publish(every: 1, on: .main, in: .common).autoconnect()

    init(referenceId: String, passTitle: String) {
        self.referenceId = referenceId
        self.passTitle = passTitle
        _viewModel = StateObject(wrappedValue: QRDisplayViewModel(referenceId: referenceId))
    }

    var body: some View {
        VStack(spacing: 0) {
            if viewModel.isLoading {
                loadingContent
            } else if let error = viewModel.errorMessage, viewModel.qrCodeString.isEmpty {
                errorContent(message: error)
            } else {
                qrContent
            }
        }
        .navigationTitle("QR Code")
        .navigationBarTitleDisplayMode(.inline)
        .background(Color(.systemGroupedBackground))
        .task {
            await viewModel.fetchQRCode()
        }
        .onReceive(timer) { _ in
            guard !viewModel.isLoading else { return }
            if viewModel.remainingSeconds > 0 {
                viewModel.remainingSeconds -= 1
            } else {
                Task { await viewModel.fetchQRCode() }
            }
        }
    }

    // MARK: - Loading

    private var loadingContent: some View {
        VStack(spacing: 16) {
            ProgressView()
                .scaleEffect(1.2)
            Text("Generating QR code...")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    // MARK: - Error

    private func errorContent(message: String) -> some View {
        VStack(spacing: 16) {
            Image(systemName: "exclamationmark.triangle")
                .font(.system(size: 40))
                .foregroundStyle(.orange)

            Text("Unable to Generate QR Code")
                .font(.headline)

            Text(message)
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)

            Button {
                Task { await viewModel.fetchQRCode() }
            } label: {
                Label("Retry", systemImage: "arrow.clockwise")
                    .fontWeight(.medium)
            }
            .buttonStyle(.bordered)
            .tint(.accentColor)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    // MARK: - QR Content

    private var qrContent: some View {
        ScrollView {
            VStack(spacing: 24) {
                Text(passTitle)
                    .font(.headline)
                    .padding(.top, 8)

                VStack(spacing: 16) {
                    if let qrImage = generateQRCode(from: viewModel.qrCodeString) {
                        Image(uiImage: qrImage)
                            .interpolation(.none)
                            .resizable()
                            .scaledToFit()
                            .frame(width: 240, height: 240)
                            .padding(20)
                            .background(.white)
                            .clipShape(RoundedRectangle(cornerRadius: 16))
                            .shadow(color: .black.opacity(0.08), radius: 8, y: 4)
                    }

                    Text("Show this code at the scanner")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                .padding(24)
                .frame(maxWidth: .infinity)
                .background(Color(.secondarySystemGroupedBackground))
                .clipShape(RoundedRectangle(cornerRadius: 16))
                .padding(.horizontal, 16)

                VStack(spacing: 10) {
                    HStack(spacing: 6) {
                        Image(systemName: "clock.fill")
                            .font(.caption)
                        Text("Refreshes in \(viewModel.remainingSeconds)s")
                            .font(.subheadline)
                            .fontWeight(.medium)
                            .monospacedDigit()
                    }
                    .foregroundStyle(viewModel.remainingSeconds <= 5 ? .red : .secondary)

                    ProgressView(value: Double(viewModel.remainingSeconds), total: Double(viewModel.validForSeconds))
                        .tint(viewModel.remainingSeconds <= 5 ? .red : .accentColor)
                        .padding(.horizontal, 40)
                }

                Button {
                    Task { await viewModel.fetchQRCode() }
                } label: {
                    Label("Refresh Now", systemImage: "arrow.clockwise")
                        .font(.subheadline.weight(.medium))
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 10)
                }
                .buttonStyle(.bordered)
                .padding(.horizontal, 16)

                Spacer(minLength: 20)
            }
        }
    }

    // MARK: - QR Code Generation

    private func generateQRCode(from string: String) -> UIImage? {
        let context = CIContext()
        let filter = CIFilter.qrCodeGenerator()

        guard let data = string.data(using: .utf8) else { return nil }
        filter.setValue(data, forKey: "inputMessage")
        filter.setValue("M", forKey: "inputCorrectionLevel")

        guard let ciImage = filter.outputImage else { return nil }

        let scale = 10.0
        let scaledImage = ciImage.transformed(by: CGAffineTransform(scaleX: scale, y: scale))

        guard let cgImage = context.createCGImage(scaledImage, from: scaledImage.extent) else {
            return nil
        }

        return UIImage(cgImage: cgImage)
    }
}
