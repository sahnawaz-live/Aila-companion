package com.aila.companion.android.ui.passdetail

import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.aila.companion.android.service.HCEService
import com.aila.companion.android.ui.theme.passStatusColor
import com.aila.companion.android.ui.theme.passTypeColor
import com.aila.companion.android.ui.theme.passTypeDisplayName
import com.aila.companion.android.ui.wallet.passTypeIcon
import com.aila.companion.data.api.CompanionApi
import com.aila.companion.domain.models.PassStatus
import com.aila.companion.domain.models.PassType
import com.aila.companion.domain.models.WalletPass
import com.aila.companion.domain.usecases.WalletUseCase
import kotlinx.coroutines.launch
import org.koin.compose.koinInject

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PassDetailScreen(
    passId: String,
    onShowQR: (String) -> Unit,
    onBack: () -> Unit,
    walletUseCase: WalletUseCase = koinInject(),
    api: CompanionApi = koinInject()
) {
    var pass by remember { mutableStateOf<WalletPass?>(null) }
    var isLoading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(passId) {
        try {
            pass = walletUseCase.getPassDetail(passId)
        } catch (e: Exception) {
            error = e.message
        } finally {
            isLoading = false
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(pass?.title ?: "Pass Detail") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back")
                    }
                }
            )
        }
    ) { padding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            when {
                isLoading -> CircularProgressIndicator(Modifier.align(Alignment.Center))
                error != null -> {
                    Column(
                        modifier = Modifier
                            .align(Alignment.Center)
                            .padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Icon(
                            Icons.Default.ErrorOutline,
                            contentDescription = null,
                            modifier = Modifier.size(64.dp),
                            tint = MaterialTheme.colorScheme.error
                        )
                        Spacer(Modifier.height(16.dp))
                        Text(
                            error ?: "Failed to load pass",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                pass != null -> PassDetailContent(pass!!, onShowQR, api)
            }
        }
    }
}

@Composable
private fun PassDetailContent(
    pass: WalletPass,
    onShowQR: (String) -> Unit,
    api: CompanionApi
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var actionStatus by remember { mutableStateOf<String?>(null) }
    val typeColor = passTypeColor(pass.passType)

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
    ) {
        // Gradient header card
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    Brush.linearGradient(
                        colors = listOf(typeColor, typeColor.copy(alpha = 0.75f))
                    )
                )
                .padding(32.dp),
            contentAlignment = Alignment.Center
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Box(
                    modifier = Modifier
                        .size(72.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(Color.White.copy(alpha = 0.2f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = passTypeIcon(pass.passType),
                        contentDescription = null,
                        modifier = Modifier.size(36.dp),
                        tint = Color.White
                    )
                }
                Spacer(Modifier.height(16.dp))
                Text(
                    text = pass.title,
                    style = MaterialTheme.typography.headlineSmall,
                    fontWeight = FontWeight.Bold,
                    color = Color.White
                )
                Text(
                    text = pass.issuerName,
                    style = MaterialTheme.typography.titleMedium,
                    color = Color.White.copy(alpha = 0.8f)
                )
                Spacer(Modifier.height(12.dp))
                // Status badge on header
                val statusColor = passStatusColor(pass.status)
                Surface(
                    color = Color.White.copy(alpha = 0.2f),
                    shape = RoundedCornerShape(8.dp)
                ) {
                    Text(
                        text = pass.status.apiValue.replaceFirstChar { it.uppercase() },
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
                        style = MaterialTheme.typography.labelMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White
                    )
                }
            }
        }

        // Info section
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            shape = RoundedCornerShape(12.dp)
        ) {
            Column(modifier = Modifier.padding(4.dp)) {
                InfoRow(Icons.Default.Category, "Type", passTypeDisplayName(pass.passType))
                HorizontalDivider(modifier = Modifier.padding(start = 52.dp))
                InfoRow(Icons.Default.Info, "Status", pass.status.apiValue.replaceFirstChar { it.uppercase() })
                if (pass.referenceId.isNotBlank()) {
                    HorizontalDivider(modifier = Modifier.padding(start = 52.dp))
                    InfoRow(Icons.Default.Tag, "Reference", pass.referenceId)
                }
                pass.validFrom?.let {
                    HorizontalDivider(modifier = Modifier.padding(start = 52.dp))
                    InfoRow(Icons.Default.CalendarMonth, "Valid From", formatDate(it))
                }
                pass.validUntil?.let {
                    HorizontalDivider(modifier = Modifier.padding(start = 52.dp))
                    InfoRow(Icons.Default.Event, "Valid Until", formatDate(it))
                }
            }
        }

        // Action status message
        actionStatus?.let { status ->
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                colors = CardDefaults.cardColors(
                    containerColor = typeColor.copy(alpha = 0.1f)
                ),
                shape = RoundedCornerShape(12.dp)
            ) {
                Row(
                    modifier = Modifier.padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        Icons.Default.Info,
                        contentDescription = null,
                        tint = typeColor,
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(Modifier.width(12.dp))
                    Text(
                        text = status,
                        style = MaterialTheme.typography.bodyMedium,
                        color = typeColor
                    )
                }
            }
            Spacer(Modifier.height(8.dp))
        }

        // Actions section
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                "Actions",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(start = 4.dp, bottom = 8.dp)
            )

            when (pass.passType) {
                PassType.QR_ACCESS -> {
                    ActionCard(
                        icon = Icons.Default.QrCode2,
                        iconColor = typeColor,
                        title = "Show QR Code",
                        subtitle = "Display access code for scanner",
                        onClick = { onShowQR(pass.referenceId) }
                    )
                }
                PassType.HOTEL_KEY -> {
                    ActionCard(
                        icon = Icons.Default.Nfc,
                        iconColor = NfcColor,
                        title = "Tap to Unlock",
                        subtitle = "Hold phone near door lock to unlock",
                        onClick = {
                            scope.launch {
                                actionStatus = "Loading NFC payload..."
                                try {
                                    val payload = api.getHotelKeyNfcPayload(pass.referenceId)
                                    HCEService.activePayload = payload.payload.encodeToByteArray()
                                    HCEService.activeTokenUid = payload.tokenUid
                                    actionStatus = "NFC ready — hold phone near door lock"
                                } catch (e: Exception) {
                                    actionStatus = "NFC error: ${e.message}"
                                }
                            }
                        }
                    )
                    Spacer(Modifier.height(8.dp))
                    ActionCard(
                        icon = Icons.Default.Bluetooth,
                        iconColor = BleColor,
                        title = "Bluetooth Unlock",
                        subtitle = "Connect via BLE for proximity unlock",
                        onClick = {
                            Toast.makeText(context, "Scanning for BLE lock...", Toast.LENGTH_SHORT).show()
                            actionStatus = "Bluetooth: scanning for nearby lock..."
                        }
                    )
                }
                PassType.TRANSIT_TICKET -> {
                    ActionCard(
                        icon = Icons.Default.QrCode2,
                        iconColor = typeColor,
                        title = "Show Ticket QR",
                        subtitle = "Display ticket for validation",
                        onClick = { onShowQR(pass.referenceId) }
                    )
                }
                PassType.NFC_TOKEN -> {
                    ActionCard(
                        icon = Icons.Default.Nfc,
                        iconColor = typeColor,
                        title = "Ready to Tap",
                        subtitle = "Hold phone near reader to authenticate",
                        onClick = {
                            scope.launch {
                                actionStatus = "Preparing NFC token..."
                                try {
                                    val payload = api.getHotelKeyNfcPayload(pass.referenceId)
                                    HCEService.activePayload = payload.payload.encodeToByteArray()
                                    HCEService.activeTokenUid = payload.tokenUid
                                    actionStatus = "NFC token active — tap to use"
                                } catch (e: Exception) {
                                    actionStatus = "NFC error: ${e.message}"
                                }
                            }
                        }
                    )
                }
                PassType.BLE_SESSION -> {
                    ActionCard(
                        icon = Icons.Default.Bluetooth,
                        iconColor = typeColor,
                        title = "Connect",
                        subtitle = "Scan and connect to BLE device",
                        onClick = {
                            Toast.makeText(context, "Scanning for BLE device...", Toast.LENGTH_SHORT).show()
                            actionStatus = "Bluetooth: scanning for device..."
                        }
                    )
                }
            }
        }

        Spacer(Modifier.height(16.dp))
    }
}

private val NfcColor = Color(0xFF34C759)
private val BleColor = Color(0xFF32ADE6)

@Composable
private fun InfoRow(icon: ImageVector, label: String, value: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            modifier = Modifier.size(20.dp),
            tint = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Spacer(Modifier.width(16.dp))
        Text(
            text = label,
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.weight(1f)
        )
        Text(
            text = value,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Medium
        )
    }
}

@Composable
private fun ActionCard(
    icon: ImageVector,
    iconColor: Color,
    title: String,
    subtitle: String,
    onClick: () -> Unit
) {
    Card(
        onClick = onClick,
        shape = RoundedCornerShape(12.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(iconColor.copy(alpha = 0.15f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    modifier = Modifier.size(22.dp),
                    tint = iconColor
                )
            }
            Spacer(Modifier.width(14.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.SemiBold
                )
                Text(
                    text = subtitle,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
    }
}

private fun formatDate(isoString: String): String {
    return try {
        val cleaned = isoString
            .replace("T", " ")
            .substringBefore(".")
            .substringBefore("Z")
        if (cleaned.length > 16) cleaned.substring(0, 16) else cleaned
    } catch (_: Exception) {
        isoString
    }
}
