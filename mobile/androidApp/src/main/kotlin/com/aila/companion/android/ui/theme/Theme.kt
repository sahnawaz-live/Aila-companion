package com.aila.companion.android.ui.theme

import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import com.aila.companion.domain.models.PassStatus
import com.aila.companion.domain.models.PassType

// Pass type colors (matching iOS)
val HotelKeyColor = Color(0xFFFF9500)
val TransitTicketColor = Color(0xFF0A84FF)
val QrAccessColor = Color(0xFFAF52DE)
val NfcTokenColor = Color(0xFF34C759)
val BleSessionColor = Color(0xFF32ADE6)

// Status colors (matching iOS)
val ActiveStatusColor = Color(0xFF34C759)
val ExpiredStatusColor = Color(0xFFFF3B30)
val RevokedStatusColor = Color(0xFFFF9500)
val UsedStatusColor = Color(0xFF8E8E93)

fun passTypeColor(passType: PassType): Color = when (passType) {
    PassType.HOTEL_KEY -> HotelKeyColor
    PassType.TRANSIT_TICKET -> TransitTicketColor
    PassType.QR_ACCESS -> QrAccessColor
    PassType.NFC_TOKEN -> NfcTokenColor
    PassType.BLE_SESSION -> BleSessionColor
}

fun passStatusColor(status: PassStatus): Color = when (status) {
    PassStatus.ACTIVE -> ActiveStatusColor
    PassStatus.EXPIRED -> ExpiredStatusColor
    PassStatus.REVOKED -> RevokedStatusColor
    PassStatus.USED -> UsedStatusColor
}

fun passTypeDisplayName(passType: PassType): String = when (passType) {
    PassType.HOTEL_KEY -> "Hotel Key"
    PassType.TRANSIT_TICKET -> "Transit Ticket"
    PassType.QR_ACCESS -> "QR Access"
    PassType.NFC_TOKEN -> "NFC Token"
    PassType.BLE_SESSION -> "BLE Session"
}

private val AilaPrimary = Color(0xFF1A73E8)
private val AilaSecondary = Color(0xFF34A853)
private val AilaTertiary = Color(0xFFFBBC04)

private val LightColorScheme = lightColorScheme(
    primary = AilaPrimary,
    secondary = AilaSecondary,
    tertiary = AilaTertiary,
    surface = Color.White,
    background = Color(0xFFF8F9FA),
)

private val DarkColorScheme = darkColorScheme(
    primary = Color(0xFF8AB4F8),
    secondary = Color(0xFF81C995),
    tertiary = Color(0xFFFDD663),
)

@Composable
fun AilaCompanionTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = when {
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context)
            else dynamicLightColorScheme(context)
        }
        darkTheme -> DarkColorScheme
        else -> LightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography(),
        content = content
    )
}
