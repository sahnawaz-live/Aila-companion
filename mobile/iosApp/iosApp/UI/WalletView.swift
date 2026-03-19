import SwiftUI
import shared

// MARK: - Wallet View

struct WalletView: View {
    @StateObject private var viewModel = WalletViewModel()

    var body: some View {
        Group {
            if viewModel.isLoading {
                loadingView
            } else if let error = viewModel.errorMessage {
                errorView(message: error)
            } else if viewModel.passes.isEmpty {
                emptyView
            } else {
                passListView
            }
        }
        .navigationTitle("Aila Companion")
        .task {
            await viewModel.loadPasses()
        }
        .refreshable {
            await viewModel.loadPasses()
        }
    }

    // MARK: - Subviews

    private var loadingView: some View {
        VStack(spacing: 16) {
            ProgressView()
                .scaleEffect(1.2)
            Text("Loading wallet...")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private func errorView(message: String) -> some View {
        VStack(spacing: 16) {
            Image(systemName: "wifi.slash")
                .font(.system(size: 48))
                .foregroundStyle(.secondary)

            Text("Not Connected")
                .font(.title3)
                .fontWeight(.semibold)

            Text(message)
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)

            Text("Pair your device to get started")
                .font(.caption)
                .foregroundStyle(.tertiary)

            Button {
                Task { await viewModel.loadPasses() }
            } label: {
                Label("Retry", systemImage: "arrow.clockwise")
                    .font(.subheadline.weight(.medium))
            }
            .buttonStyle(.bordered)
            .tint(.accentColor)
            .padding(.top, 8)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var emptyView: some View {
        VStack(spacing: 16) {
            Image(systemName: "wallet.pass")
                .font(.system(size: 48))
                .foregroundStyle(.secondary)

            Text("Your Wallet is Empty")
                .font(.title3)
                .fontWeight(.semibold)

            Text("Keys, passes, and tickets will appear here once they are added to your account.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var passListView: some View {
        List(viewModel.passes, id: \.id) { pass in
            NavigationLink(destination: PassDetailView(pass: pass)) {
                PassRowView(pass: pass)
            }
        }
        .listStyle(.insetGrouped)
    }
}

// MARK: - Pass Row View

struct PassRowView: View {
    let pass: WalletPass

    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: pass.passType.iconName)
                .font(.title2)
                .foregroundStyle(.white)
                .frame(width: 44, height: 44)
                .background(pass.passType.themeColor)
                .clipShape(RoundedRectangle(cornerRadius: 10))

            VStack(alignment: .leading, spacing: 3) {
                Text(pass.title)
                    .font(.body)
                    .fontWeight(.semibold)
                    .lineLimit(1)

                Text(pass.issuerName)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)

                if let subtitle = pass.subtitle {
                    Text(subtitle)
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                        .lineLimit(1)
                }
            }

            Spacer()

            StatusBadge(status: pass.status)
        }
        .padding(.vertical, 4)
    }
}

// MARK: - Status Badge

struct StatusBadge: View {
    let status: PassStatus

    var body: some View {
        Text(status.displayName)
            .font(.caption2)
            .fontWeight(.semibold)
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .foregroundStyle(status.color)
            .background(status.color.opacity(0.12))
            .clipShape(Capsule())
    }
}

#Preview {
    NavigationStack {
        WalletView()
    }
}
