package com.aila.companion.data.local

import android.content.Context
import android.content.SharedPreferences
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

actual class TokenStorage(context: Context) {
    private val prefs: SharedPreferences = try {
        val masterKey = MasterKey.Builder(context)
            .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
            .build()
        EncryptedSharedPreferences.create(
            context,
            "aila_companion_prefs",
            masterKey,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
        )
    } catch (e: Exception) {
        // Fallback to regular shared prefs if encrypted fails
        context.getSharedPreferences("aila_companion_prefs", Context.MODE_PRIVATE)
    }

    actual fun saveDeviceToken(token: String) {
        prefs.edit().putString("device_token", token).apply()
    }

    actual fun getDeviceToken(): String? = prefs.getString("device_token", null)

    actual fun saveDeviceId(deviceId: String) {
        prefs.edit().putString("device_id", deviceId).apply()
    }

    actual fun getDeviceId(): String? = prefs.getString("device_id", null)

    actual fun saveUserId(userId: String) {
        prefs.edit().putString("user_id", userId).apply()
    }

    actual fun getUserId(): String? = prefs.getString("user_id", null)

    actual fun saveBaseUrl(url: String) {
        prefs.edit().putString("base_url", url).apply()
    }

    actual fun getBaseUrl(): String? = prefs.getString("base_url", null)

    actual fun clear() {
        prefs.edit().clear().apply()
    }
}
