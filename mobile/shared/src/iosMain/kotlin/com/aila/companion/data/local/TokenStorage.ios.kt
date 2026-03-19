package com.aila.companion.data.local

import platform.Foundation.NSUserDefaults

actual class TokenStorage {
    private val defaults = NSUserDefaults.standardUserDefaults

    actual fun saveDeviceToken(token: String) {
        defaults.setObject(token, forKey = "device_token")
    }

    actual fun getDeviceToken(): String? =
        defaults.stringForKey("device_token")

    actual fun saveDeviceId(deviceId: String) {
        defaults.setObject(deviceId, forKey = "device_id")
    }

    actual fun getDeviceId(): String? =
        defaults.stringForKey("device_id")

    actual fun saveUserId(userId: String) {
        defaults.setObject(userId, forKey = "user_id")
    }

    actual fun getUserId(): String? =
        defaults.stringForKey("user_id")

    actual fun saveBaseUrl(url: String) {
        defaults.setObject(url, forKey = "base_url")
    }

    actual fun getBaseUrl(): String? =
        defaults.stringForKey("base_url")

    actual fun clear() {
        listOf("device_token", "device_id", "user_id", "base_url").forEach {
            defaults.removeObjectForKey(it)
        }
    }
}
