package com.aila.companion.data.models

import kotlinx.datetime.Instant
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class PairInitiateRequest(
    @SerialName("user_id") val userId: String
)

@Serializable
data class PairInitiateResponse(
    @SerialName("pairing_code") val pairingCode: String,
    val challenge: String,
    @SerialName("expires_at") val expiresAt: String,
    @SerialName("deep_link") val deepLink: String,
    @SerialName("qr_payload") val qrPayload: String
)

@Serializable
data class PairCompleteRequest(
    @SerialName("pairing_code") val pairingCode: String,
    @SerialName("challenge_signature") val challengeSignature: String,
    @SerialName("public_key") val publicKey: String,
    @SerialName("device_name") val deviceName: String,
    val platform: String,
    @SerialName("device_fingerprint") val deviceFingerprint: String
)

@Serializable
data class PairCompleteResponse(
    @SerialName("device_id") val deviceId: String,
    @SerialName("device_token") val deviceToken: String,
    @SerialName("expires_at") val expiresAt: String
)

@Serializable
data class PassResponse(
    val id: String,
    @SerialName("pass_type") val passType: String,
    @SerialName("reference_id") val referenceId: String,
    @SerialName("issuer_name") val issuerName: String,
    @SerialName("issuer_id") val issuerId: String? = null,
    val title: String,
    val subtitle: String? = null,
    val status: String,
    @SerialName("valid_from") val validFrom: String? = null,
    @SerialName("valid_until") val validUntil: String? = null,
    val metadata: Map<String, String>? = null
)

@Serializable
data class WalletResponse(
    val passes: List<PassResponse>,
    val total: Int
)

@Serializable
data class HotelKeyResponse(
    val id: String,
    @SerialName("pass_id") val passId: String,
    @SerialName("hotel_name") val hotelName: String,
    @SerialName("room_number") val roomNumber: String,
    val floor: String? = null,
    @SerialName("access_zones") val accessZones: List<String>,
    @SerialName("check_in") val checkIn: String? = null,
    @SerialName("check_out") val checkOut: String? = null,
    val status: String,
    @SerialName("has_ble") val hasBle: Boolean = false
)

@Serializable
data class TransitTicketResponse(
    val id: String,
    @SerialName("pass_id") val passId: String,
    @SerialName("provider_name") val providerName: String,
    @SerialName("ticket_type") val ticketType: String,
    val zone: String? = null,
    @SerialName("rides_remaining") val ridesRemaining: Int? = null,
    @SerialName("rides_used") val ridesUsed: Int,
    val status: String,
    @SerialName("has_nfc") val hasNfc: Boolean = false
)

@Serializable
data class QRCurrentResponse(
    @SerialName("qr_code") val qrCode: String,
    @SerialName("valid_for_seconds") val validForSeconds: Int,
    @SerialName("qr_image_base64") val qrImageBase64: String? = null
)

@Serializable
data class NFCPayloadResponse(
    @SerialName("token_uid") val tokenUid: String,
    val payload: String,
    @SerialName("anti_replay_counter") val antiReplayCounter: Int
)

@Serializable
data class AccessLogEntry(
    val id: String,
    val action: String,
    val medium: String,
    val result: String,
    val location: String? = null,
    @SerialName("created_at") val createdAt: String? = null
)

@Serializable
data class AccessLogListResponse(
    val logs: List<AccessLogEntry>,
    val total: Int
)

@Serializable
data class RecordAccessRequest(
    @SerialName("pass_id") val passId: String,
    val action: String,
    val medium: String,
    val result: String,
    val location: String? = null,
    @SerialName("failure_reason") val failureReason: String? = null
)

@Serializable
data class DeviceResponse(
    val id: String,
    @SerialName("device_name") val deviceName: String,
    val platform: String,
    val status: String
)

@Serializable
data class DeviceListResponse(
    val devices: List<DeviceResponse>,
    val total: Int
)

@Serializable
data class ApiError(
    val error: ErrorDetail? = null,
    val message: String? = null
)

@Serializable
data class ErrorDetail(
    val code: String,
    val message: String
)
