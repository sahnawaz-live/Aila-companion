import Foundation
import CoreNFC

// MARK: - NFC Session Manager

/// Manages CoreNFC reader sessions for tap-to-unlock functionality.
///
/// This class handles NDEF tag reading/writing for hotel keys and NFC tokens.
/// It is designed as a singleton so that only one NFC session is active at a time
/// (iOS enforces this constraint at the OS level).
///
/// ## Usage
/// ```swift
/// NFCSessionManager.shared.startSession()
/// ```
///
/// ## Requirements
/// - Device must support NFC (iPhone 7 and later).
/// - `NFCReaderUsageDescription` must be set in Info.plist.
/// - For ISO 7816 tags, the AID must be listed in Info.plist under
///   `com.apple.developer.nfc.readersession.iso7816.select-identifiers`.
final class NFCSessionManager: NSObject, ObservableObject {

    static let shared = NFCSessionManager()

    /// Whether an NFC session is currently active.
    @Published var isSessionActive: Bool = false

    /// The last message read from an NFC tag, if any.
    @Published var lastReadMessage: String?

    /// The last error encountered, if any.
    @Published var lastError: String?

    /// The payload to write to the next tag (set before calling startWriteSession).
    var pendingWritePayload: String?

    private var session: NFCNDEFReaderSession?

    private override init() {
        super.init()
    }

    // MARK: - Public API

    /// Whether the current device supports NFC reading.
    var isNFCAvailable: Bool {
        NFCNDEFReaderSession.readingAvailable
    }

    /// Start an NFC reader session. The user will see the standard iOS NFC scan sheet.
    /// - Parameter alertMessage: Custom message shown on the NFC scan sheet.
    func startSession(alertMessage: String = "Hold your iPhone near the access point.") {
        guard isNFCAvailable else {
            lastError = "NFC is not available on this device."
            return
        }

        // Invalidate any existing session before starting a new one.
        session?.invalidate()

        lastError = nil
        lastReadMessage = nil

        session = NFCNDEFReaderSession(
            delegate: self,
            queue: nil,
            invalidateAfterFirstRead: false
        )
        session?.alertMessage = alertMessage
        session?.begin()

        isSessionActive = true
    }

    /// Invalidate the current NFC session.
    func stopSession(errorMessage: String? = nil) {
        if let error = errorMessage {
            session?.invalidate(errorMessage: error)
        } else {
            session?.invalidate()
        }
        session = nil
        isSessionActive = false
    }
}

// MARK: - NFCNDEFReaderSessionDelegate

extension NFCSessionManager: NFCNDEFReaderSessionDelegate {

    func readerSessionDidBecomeActive(_ session: NFCNDEFReaderSession) {
        // Session is active and scanning for tags.
        DispatchQueue.main.async {
            self.isSessionActive = true
        }
    }

    func readerSession(_ session: NFCNDEFReaderSession, didInvalidateWithError error: Error) {
        DispatchQueue.main.async {
            self.isSessionActive = false

            // Don't treat user cancellation as an error.
            let nfcError = error as? NFCReaderError
            if nfcError?.code != .readerSessionInvalidationErrorUserCanceled {
                self.lastError = error.localizedDescription
            }
        }
    }

    func readerSession(_ session: NFCNDEFReaderSession, didDetectNDEFs messages: [NFCNDEFMessage]) {
        // Called when tags are detected and read in single-read mode.
        processMessages(messages)
    }

    func readerSession(_ session: NFCNDEFReaderSession, didDetect tags: [NFCNDEFTag]) {
        // Called when tags are detected in multi-read mode.
        guard let tag = tags.first else {
            session.invalidate(errorMessage: "No tag found.")
            return
        }

        session.connect(to: tag) { [weak self] error in
            if let error = error {
                session.invalidate(errorMessage: "Connection failed: \(error.localizedDescription)")
                return
            }

            tag.queryNDEFStatus { status, capacity, error in
                guard error == nil else {
                    session.invalidate(errorMessage: "Failed to query tag.")
                    return
                }

                switch status {
                case .notSupported:
                    session.invalidate(errorMessage: "Tag is not supported.")

                case .readOnly, .readWrite:
                    // If we have a payload to write, write it.
                    if let payload = self?.pendingWritePayload,
                       status == .readWrite {
                        self?.writeToTag(tag: tag, session: session, payload: payload)
                    } else {
                        // Read the tag.
                        self?.readTag(tag: tag, session: session)
                    }

                @unknown default:
                    session.invalidate(errorMessage: "Unknown tag status.")
                }
            }
        }
    }

    // MARK: - Private Helpers

    private func readTag(tag: NFCNDEFTag, session: NFCNDEFReaderSession) {
        tag.readNDEF { [weak self] message, error in
            if let error = error {
                session.invalidate(errorMessage: "Read failed: \(error.localizedDescription)")
                return
            }

            if let message = message {
                self?.processMessages([message])
            }

            session.alertMessage = "Tag read successfully."
            session.invalidate()
        }
    }

    private func writeToTag(tag: NFCNDEFTag, session: NFCNDEFReaderSession, payload: String) {
        guard let payloadData = payload.data(using: .utf8) else {
            session.invalidate(errorMessage: "Invalid payload data.")
            return
        }

        let ndefPayload = NFCNDEFPayload(
            format: .nfcWellKnown,
            type: "T".data(using: .utf8)!,
            identifier: Data(),
            payload: payloadData
        )

        let ndefMessage = NFCNDEFMessage(records: [ndefPayload])

        tag.writeNDEF(ndefMessage) { [weak self] error in
            if let error = error {
                session.invalidate(errorMessage: "Write failed: \(error.localizedDescription)")
            } else {
                session.alertMessage = "Access granted."
                session.invalidate()
                DispatchQueue.main.async {
                    self?.pendingWritePayload = nil
                }
            }
        }
    }

    private func processMessages(_ messages: [NFCNDEFMessage]) {
        var combined = ""
        for message in messages {
            for record in message.records {
                if let text = String(data: record.payload, encoding: .utf8) {
                    combined += text
                }
            }
        }

        DispatchQueue.main.async {
            self.lastReadMessage = combined.isEmpty ? nil : combined
        }
    }
}
