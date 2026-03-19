import SwiftUI
import shared

@main
struct AilaCompanionApp: App {
    @StateObject private var bleManager = BLEManager()

    init() {
        KoinHelperKt.doInitKoin()
    }

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(bleManager)
        }
    }
}

struct ContentView: View {
    @State private var selectedTab: Tab = .wallet

    enum Tab: String, CaseIterable {
        case wallet, pair, settings
    }

    var body: some View {
        TabView(selection: $selectedTab) {
            NavigationStack {
                WalletView()
            }
            .tabItem {
                Label("Wallet", systemImage: "wallet.pass.fill")
            }
            .tag(Tab.wallet)

            NavigationStack {
                PairingView()
            }
            .tabItem {
                Label("Pair", systemImage: "link.circle.fill")
            }
            .tag(Tab.pair)

            NavigationStack {
                SettingsView()
            }
            .tabItem {
                Label("Settings", systemImage: "gearshape.fill")
            }
            .tag(Tab.settings)
        }
        .tint(.accentColor)
    }
}
