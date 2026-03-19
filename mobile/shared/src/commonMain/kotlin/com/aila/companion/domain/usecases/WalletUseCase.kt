package com.aila.companion.domain.usecases

import com.aila.companion.data.api.CompanionApi
import com.aila.companion.data.local.TokenStorage
import com.aila.companion.data.models.PassResponse
import com.aila.companion.domain.models.PassStatus
import com.aila.companion.domain.models.PassType
import com.aila.companion.domain.models.WalletPass

class WalletUseCase(
    private val api: CompanionApi,
    private val tokenStorage: TokenStorage
) {
    @Throws(Exception::class)
    suspend fun getWalletPasses(): List<WalletPass> {
        ensureAuthenticated()
        val response = api.getWallet()
        return response.passes.map { it.toDomain() }
    }

    @Throws(Exception::class)
    suspend fun getPassDetail(passId: String): WalletPass {
        ensureAuthenticated()
        val response = api.getPass(passId)
        return response.toDomain()
    }

    private fun ensureAuthenticated() {
        val token = tokenStorage.getDeviceToken()
            ?: throw IllegalStateException("Not paired. Please pair your device first.")
        api.setDeviceToken(token)
    }

    private fun PassResponse.toDomain() = WalletPass(
        id = id,
        passType = PassType.fromApi(passType),
        referenceId = referenceId,
        issuerName = issuerName,
        title = title,
        subtitle = subtitle,
        status = PassStatus.fromApi(status),
        validFrom = validFrom,
        validUntil = validUntil,
    )
}
