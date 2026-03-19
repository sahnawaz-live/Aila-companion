import Foundation
import shared

@MainActor
final class PassDetailViewModel: ObservableObject {
    @Published var pass: WalletPass?
    @Published var isLoading = true
    @Published var errorMessage: String?
    @Published var actionStatus: String?

    private let walletUseCase: WalletUseCase
    private let api: CompanionApi

    init() {
        let helper = KoinHelper()
        self.walletUseCase = helper.getWalletUseCase()
        self.api = helper.getCompanionApi()
    }

    func loadPass(passId: String) async {
        isLoading = true
        do {
            pass = try await walletUseCase.getPassDetail(passId: passId)
        } catch {
            errorMessage = error.localizedDescription
        }
        isLoading = false
    }

    func fetchNfcPayload(referenceId: String) async {
        actionStatus = "Loading NFC payload..."
        do {
            let payload = try await api.getHotelKeyNfcPayload(keyId: referenceId)
            NFCSessionManager.shared.pendingWritePayload = payload.payload
            actionStatus = "NFC ready — hold phone near reader"
        } catch {
            actionStatus = "NFC error: \(error.localizedDescription)"
        }
    }
}
