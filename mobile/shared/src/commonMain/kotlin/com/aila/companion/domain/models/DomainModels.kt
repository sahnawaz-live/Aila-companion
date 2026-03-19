package com.aila.companion.domain.models

data class WalletPass(
    val id: String,
    val passType: PassType,
    val referenceId: String,
    val issuerName: String,
    val title: String,
    val subtitle: String?,
    val status: PassStatus,
    val validFrom: String?,
    val validUntil: String?,
)

enum class PassType(val apiValue: String) {
    HOTEL_KEY("hotel_key"),
    TRANSIT_TICKET("transit_ticket"),
    QR_ACCESS("qr_access"),
    NFC_TOKEN("nfc_token"),
    BLE_SESSION("ble_session");

    companion object {
        fun fromApi(value: String): PassType =
            entries.find { it.apiValue == value } ?: HOTEL_KEY
    }
}

enum class PassStatus(val apiValue: String) {
    ACTIVE("active"),
    EXPIRED("expired"),
    REVOKED("revoked"),
    USED("used");

    companion object {
        fun fromApi(value: String): PassStatus =
            entries.find { it.apiValue == value } ?: ACTIVE
    }
}

data class PairingState(
    val isPaired: Boolean,
    val deviceId: String?,
    val deviceToken: String?,
    val userId: String?
)
