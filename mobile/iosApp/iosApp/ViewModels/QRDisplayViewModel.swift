import Foundation
import shared

@MainActor
final class QRDisplayViewModel: ObservableObject {
    @Published var qrCodeString = ""
    @Published var validForSeconds = 30
    @Published var remainingSeconds = 30
    @Published var isLoading = true
    @Published var errorMessage: String?

    private let api: CompanionApi
    let referenceId: String

    init(referenceId: String) {
        let helper = KoinHelper()
        self.api = helper.getCompanionApi()
        self.referenceId = referenceId
    }

    func fetchQRCode() async {
        do {
            let response = try await api.getCurrentQR(codeId: referenceId)
            qrCodeString = response.qrCode
            validForSeconds = max(Int(response.validForSeconds), 1)
            remainingSeconds = validForSeconds
            errorMessage = nil
        } catch {
            if qrCodeString.isEmpty {
                qrCodeString = "aila-qr://\(referenceId):demo-\(Int(Date().timeIntervalSince1970))"
            }
            remainingSeconds = 5
            errorMessage = error.localizedDescription
        }
        isLoading = false
    }
}
