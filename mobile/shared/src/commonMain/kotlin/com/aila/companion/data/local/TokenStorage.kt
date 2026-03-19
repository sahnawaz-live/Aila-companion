package com.aila.companion.data.local

expect class TokenStorage {
    fun saveDeviceToken(token: String)
    fun getDeviceToken(): String?
    fun saveDeviceId(deviceId: String)
    fun getDeviceId(): String?
    fun saveUserId(userId: String)
    fun getUserId(): String?
    fun saveBaseUrl(url: String)
    fun getBaseUrl(): String?
    fun clear()
}
