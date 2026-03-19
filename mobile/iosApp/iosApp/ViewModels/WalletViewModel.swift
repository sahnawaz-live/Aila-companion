import Foundation
import shared

@MainActor
final class WalletViewModel: ObservableObject {
    @Published var passes: [WalletPass] = []
    @Published var isLoading = true
    @Published var errorMessage: String?

    private let walletUseCase: WalletUseCase

    init() {
        let helper = KoinHelper()
        self.walletUseCase = helper.getWalletUseCase()
    }

    func loadPasses() async {
        isLoading = passes.isEmpty
        errorMessage = nil
        do {
            let result = try await walletUseCase.getWalletPasses()
            passes = result
            errorMessage = nil
        } catch {
            if passes.isEmpty {
                errorMessage = error.localizedDescription
            }
        }
        isLoading = false
    }
}
