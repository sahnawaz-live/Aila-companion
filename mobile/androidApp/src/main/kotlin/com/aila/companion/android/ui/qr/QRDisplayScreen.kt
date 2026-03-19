package com.aila.companion.android.ui.qr

import android.graphics.Bitmap
import android.graphics.Color
import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.ErrorOutline
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.aila.companion.data.api.CompanionApi
import com.google.zxing.BarcodeFormat
import com.google.zxing.qrcode.QRCodeWriter
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import org.koin.compose.koinInject

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QRDisplayScreen(
    codeId: String,
    onBack: () -> Unit,
    api: CompanionApi = koinInject()
) {
    var qrData by remember { mutableStateOf<String?>(null) }
    var totalSeconds by remember { mutableIntStateOf(30) }
    var timeRemaining by remember { mutableIntStateOf(30) }
    var isLoading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    suspend fun fetchQR() {
        try {
            val response = api.getCurrentQR(codeId)
            qrData = response.qrCode
            totalSeconds = maxOf(response.validForSeconds, 1)
            timeRemaining = totalSeconds
            error = null
        } catch (e: Exception) {
            if (qrData == null) {
                qrData = "aila-qr://$codeId:demo-${System.currentTimeMillis()}"
            }
            totalSeconds = 30
            timeRemaining = 5
            error = e.message
        } finally {
            isLoading = false
        }
    }

    // Initial fetch
    LaunchedEffect(codeId) { fetchQR() }

    // Countdown + auto-refresh
    LaunchedEffect(timeRemaining) {
        if (timeRemaining > 0) {
            delay(1000)
            timeRemaining--
        } else if (!isLoading) {
            fetchQR()
        }
    }

    val isExpiring = timeRemaining <= 5
    val timerColor by animateColorAsState(
        targetValue = if (isExpiring)
            MaterialTheme.colorScheme.error
        else
            MaterialTheme.colorScheme.primary,
        label = "timerColor"
    )

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Access QR Code") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            if (isLoading) {
                CircularProgressIndicator()
                Spacer(Modifier.height(16.dp))
                Text(
                    "Generating QR code...",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            } else if (qrData != null) {
                Text(
                    text = "Show this code at the scanner",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Medium,
                    textAlign = TextAlign.Center
                )

                Spacer(Modifier.height(24.dp))

                // QR Code card
                val bitmap = remember(qrData) { generateQRBitmap(qrData!!, 400) }
                bitmap?.let {
                    Box(
                        modifier = Modifier
                            .shadow(8.dp, RoundedCornerShape(16.dp))
                            .clip(RoundedCornerShape(16.dp))
                            .background(androidx.compose.ui.graphics.Color.White)
                            .padding(20.dp)
                    ) {
                        Image(
                            bitmap = it.asImageBitmap(),
                            contentDescription = "QR Code",
                            modifier = Modifier.size(240.dp)
                        )
                    }
                }

                Spacer(Modifier.height(32.dp))

                // Countdown timer
                LinearProgressIndicator(
                    progress = { timeRemaining.toFloat() / totalSeconds.toFloat() },
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(6.dp)
                        .clip(RoundedCornerShape(3.dp)),
                    color = timerColor,
                    trackColor = timerColor.copy(alpha = 0.12f),
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = "Refreshing in ${timeRemaining}s",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = if (isExpiring) FontWeight.SemiBold else FontWeight.Normal,
                    color = timerColor
                )

                Spacer(Modifier.height(20.dp))

                OutlinedButton(
                    onClick = {
                        scope.launch {
                            isLoading = true
                            fetchQR()
                        }
                    }
                ) {
                    Icon(Icons.Default.Refresh, contentDescription = null, Modifier.size(18.dp))
                    Spacer(Modifier.width(8.dp))
                    Text("Refresh Now")
                }
            } else {
                Icon(
                    Icons.Default.ErrorOutline,
                    contentDescription = null,
                    modifier = Modifier.size(64.dp),
                    tint = MaterialTheme.colorScheme.error
                )
                Spacer(Modifier.height(16.dp))
                Text(
                    text = error ?: "Failed to load QR code",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = { scope.launch { isLoading = true; fetchQR() } }) {
                    Text("Retry")
                }
            }
        }
    }
}

private fun generateQRBitmap(content: String, size: Int): Bitmap? {
    return try {
        val writer = QRCodeWriter()
        val bitMatrix = writer.encode(content, BarcodeFormat.QR_CODE, size, size)
        val bitmap = Bitmap.createBitmap(size, size, Bitmap.Config.RGB_565)
        for (x in 0 until size) {
            for (y in 0 until size) {
                bitmap.setPixel(x, y, if (bitMatrix[x, y]) Color.BLACK else Color.WHITE)
            }
        }
        bitmap
    } catch (_: Exception) {
        null
    }
}
