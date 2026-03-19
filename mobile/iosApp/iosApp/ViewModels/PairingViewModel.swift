import Foundation
import shared
import UIKit

@MainActor
final class PairingViewModel: ObservableObject {
    @Published var pairingState: PairingState
    @Published var serverUrl: String
    @Published var pairingCode = ""
    @Published var isPairing = false
    @Published var statusMessage: String?
    @Published var statusIsError = false

    private let pairingUseCase: PairingUseCase

    init() {
        let helper = KoinHelper()
        self.pairingUseCase = helper.getPairingUseCase()
        self.pairingState = pairingUseCase.getPairingState()

        let storage = helper.getTokenStorage()
        self.serverUrl = storage.getBaseUrl() ?? "http://localhost:8000"
    }

    func pairDevice() async {
        isPairing = true
        statusMessage = nil
        do {
            pairingUseCase.setBaseUrl(url: serverUrl.trimmingCharacters(in: .whitespaces))

            let deviceName = UIDevice.current.name
            let fingerprint = UIDevice.current.identifierForVendor?.uuidString ?? UUID().uuidString
            let timestamp = Int(Date().timeIntervalSince1970)

            let result = try await pairingUseCase.completePairing(
                pairingCode: pairingCode,
                challenge: "pairing-challenge",
                challengeSignature: "device-sig-\(timestamp)",
                publicKey: "device-pubkey-ios",
                deviceName: deviceName,
                platform: "ios",
                deviceFingerprint: fingerprint,
                baseUrl: serverUrl.trimmingCharacters(in: .whitespaces)
            )
            pairingState = result
            statusMessage = "Paired successfully!"
            statusIsError = false
        } catch {
            statusMessage = "Pairing failed: \(error.localizedDescription)"
            statusIsError = true
        }
        isPairing = false
    }

    func unpairDevice() {
        pairingUseCase.unpair()
        pairingState = pairingUseCase.getPairingState()
        statusMessage = "Device unpaired"
        statusIsError = false
    }

    func refreshState() {
        pairingState = pairingUseCase.getPairingState()
    }
}
