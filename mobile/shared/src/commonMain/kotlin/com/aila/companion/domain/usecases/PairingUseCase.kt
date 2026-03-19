package com.aila.companion.domain.usecases

import com.aila.companion.data.api.CompanionApi
import com.aila.companion.data.local.TokenStorage
import com.aila.companion.data.models.PairCompleteRequest
import com.aila.companion.domain.models.PairingState

class PairingUseCase(
    private val api: CompanionApi,
    private val tokenStorage: TokenStorage
) {
    fun getPairingState(): PairingState {
        return PairingState(
            isPaired = tokenStorage.getDeviceToken() != null,
            deviceId = tokenStorage.getDeviceId(),
            deviceToken = tokenStorage.getDeviceToken(),
            userId = tokenStorage.getUserId()
        )
    }

    @Throws(Exception::class)
    suspend fun completePairing(
        pairingCode: String,
        challenge: String,
        challengeSignature: String,
        publicKey: String,
        deviceName: String,
        platform: String,
        deviceFingerprint: String,
        baseUrl: String? = null
    ): PairingState {
        // Save base URL if provided
        if (!baseUrl.isNullOrBlank()) {
            tokenStorage.saveBaseUrl(baseUrl)
            api.updateBaseUrl(baseUrl)
        }

        val response = api.completePairing(
            PairCompleteRequest(
                pairingCode = pairingCode,
                challengeSignature = challengeSignature,
                publicKey = publicKey,
                deviceName = deviceName,
                platform = platform,
                deviceFingerprint = deviceFingerprint
            )
        )

        tokenStorage.saveDeviceToken(response.deviceToken)
        tokenStorage.saveDeviceId(response.deviceId)
        api.setDeviceToken(response.deviceToken)

        return PairingState(
            isPaired = true,
            deviceId = response.deviceId,
            deviceToken = response.deviceToken,
            userId = tokenStorage.getUserId()
        )
    }

    fun unpair() {
        api.clearDeviceToken()
        tokenStorage.clear()
    }

    fun setBaseUrl(url: String) {
        tokenStorage.saveBaseUrl(url)
        api.updateBaseUrl(url)
    }
}
