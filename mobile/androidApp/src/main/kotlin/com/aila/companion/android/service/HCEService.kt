package com.aila.companion.android.service

import android.nfc.cardemulation.HostApduService
import android.os.Bundle
import android.util.Log

/**
 * Host Card Emulation service for NFC door access.
 * Emulates an NFC card that hotel door locks and transit gates can read.
 */
class HCEService : HostApduService() {

    companion object {
        private const val TAG = "AilaHCE"

        // ISO 7816-4 SELECT command
        private val SELECT_AID = byteArrayOf(
            0x00.toByte(), 0xA4.toByte(), 0x04.toByte(), 0x00.toByte()
        )

        // Aila AID: F0414952414B4559 ("AIRAKEY" in hex)
        private val AILA_AID = byteArrayOf(
            0xF0.toByte(), 0x41.toByte(), 0x49.toByte(), 0x52.toByte(),
            0x41.toByte(), 0x4B.toByte(), 0x45.toByte(), 0x59.toByte()
        )

        // Status words
        private val SW_OK = byteArrayOf(0x90.toByte(), 0x00.toByte())
        private val SW_NOT_FOUND = byteArrayOf(0x6A.toByte(), 0x82.toByte())
        private val SW_ERROR = byteArrayOf(0x6F.toByte(), 0x00.toByte())

        // Currently loaded NFC payload (set by the app when a key is activated)
        @Volatile
        var activePayload: ByteArray? = null

        @Volatile
        var activeTokenUid: String? = null
    }

    override fun processCommandApdu(commandApdu: ByteArray, extras: Bundle?): ByteArray {
        Log.d(TAG, "Received APDU: ${commandApdu.toHex()}")

        // Check for SELECT command
        if (commandApdu.size >= 4 &&
            commandApdu[0] == SELECT_AID[0] &&
            commandApdu[1] == SELECT_AID[1] &&
            commandApdu[2] == SELECT_AID[2] &&
            commandApdu[3] == SELECT_AID[3]
        ) {
            Log.d(TAG, "SELECT AID received")
            return SW_OK
        }

        // For any other command, return the active payload
        val payload = activePayload
        return if (payload != null) {
            Log.d(TAG, "Returning payload: ${payload.size} bytes")
            payload + SW_OK
        } else {
            Log.d(TAG, "No active payload")
            SW_NOT_FOUND
        }
    }

    override fun onDeactivated(reason: Int) {
        Log.d(TAG, "HCE deactivated: reason=$reason")
    }

    private fun ByteArray.toHex(): String = joinToString("") { "%02X".format(it) }
}
