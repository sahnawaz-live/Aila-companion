package com.aila.companion.data.api

import com.aila.companion.data.models.*
import io.ktor.client.*
import io.ktor.client.call.*
import io.ktor.client.plugins.*
import io.ktor.client.plugins.contentnegotiation.*
import io.ktor.client.plugins.logging.*
import io.ktor.client.request.*
import io.ktor.http.*
import io.ktor.serialization.kotlinx.json.*
import kotlinx.serialization.json.Json

class CompanionApi(baseUrl: String) {
    private var currentBaseUrl: String = baseUrl
    private var deviceToken: String? = null

    private val json = Json {
        ignoreUnknownKeys = true
        isLenient = true
        encodeDefaults = true
    }

    private val client = HttpClient {
        install(ContentNegotiation) {
            json(this@CompanionApi.json)
        }
        install(Logging) {
            level = LogLevel.BODY
        }
        defaultRequest {
            contentType(ContentType.Application.Json)
        }
    }

    fun setDeviceToken(token: String) {
        deviceToken = token
    }

    fun clearDeviceToken() {
        deviceToken = null
    }

    fun updateBaseUrl(url: String) {
        currentBaseUrl = url.trimEnd('/')
    }

    private fun HttpRequestBuilder.withAuth() {
        deviceToken?.let {
            header("Authorization", "Bearer $it")
        }
    }

    // Device Pairing
    @Throws(Exception::class)
    suspend fun initiatePairing(userId: String): PairInitiateResponse {
        return client.post("$currentBaseUrl/api/v1/devices/pair/initiate") {
            setBody(PairInitiateRequest(userId))
        }.body()
    }

    @Throws(Exception::class)
    suspend fun completePairing(request: PairCompleteRequest): PairCompleteResponse {
        return client.post("$currentBaseUrl/api/v1/devices/pair/complete") {
            setBody(request)
        }.body()
    }

    @Throws(Exception::class)
    suspend fun listDevices(): DeviceListResponse {
        return client.get("$currentBaseUrl/api/v1/devices") { withAuth() }.body()
    }

    // Wallet
    @Throws(Exception::class)
    suspend fun getWallet(): WalletResponse {
        return client.get("$currentBaseUrl/api/v1/wallet") { withAuth() }.body()
    }

    @Throws(Exception::class)
    suspend fun getPass(passId: String): PassResponse {
        return client.get("$currentBaseUrl/api/v1/wallet/$passId") { withAuth() }.body()
    }

    @Throws(Exception::class)
    suspend fun syncWallet(since: String): WalletResponse {
        return client.get("$currentBaseUrl/api/v1/wallet/sync") {
            withAuth()
            parameter("since", since)
        }.body()
    }

    // Hotel Keys
    @Throws(Exception::class)
    suspend fun getHotelKey(keyId: String): HotelKeyResponse {
        return client.get("$currentBaseUrl/api/v1/hotel-keys/$keyId") { withAuth() }.body()
    }

    @Throws(Exception::class)
    suspend fun activateHotelKey(keyId: String): HotelKeyResponse {
        return client.post("$currentBaseUrl/api/v1/hotel-keys/$keyId/activate") { withAuth() }.body()
    }

    @Throws(Exception::class)
    suspend fun getHotelKeyNfcPayload(keyId: String): NFCPayloadResponse {
        return client.get("$currentBaseUrl/api/v1/hotel-keys/$keyId/nfc-payload") { withAuth() }.body()
    }

    // Transit
    @Throws(Exception::class)
    suspend fun getTransitTicket(ticketId: String): TransitTicketResponse {
        return client.get("$currentBaseUrl/api/v1/transit/$ticketId") { withAuth() }.body()
    }

    @Throws(Exception::class)
    suspend fun validateRide(ticketId: String): TransitTicketResponse {
        return client.post("$currentBaseUrl/api/v1/transit/$ticketId/validate") { withAuth() }.body()
    }

    // QR Access
    @Throws(Exception::class)
    suspend fun getCurrentQR(codeId: String): QRCurrentResponse {
        return client.get("$currentBaseUrl/api/v1/qr-access/$codeId/current") { withAuth() }.body()
    }

    // Access Log
    @Throws(Exception::class)
    suspend fun getAccessLog(passId: String? = null, limit: Int = 50): AccessLogListResponse {
        return client.get("$currentBaseUrl/api/v1/access-log") {
            withAuth()
            passId?.let { parameter("pass_id", it) }
            parameter("limit", limit)
        }.body()
    }

    @Throws(Exception::class)
    suspend fun recordAccess(request: RecordAccessRequest): AccessLogEntry {
        return client.post("$currentBaseUrl/api/v1/access-log") {
            withAuth()
            setBody(request)
        }.body()
    }
}
