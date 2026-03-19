package com.aila.companion.android.ui.settings

import android.os.Build
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.aila.companion.android.ui.theme.BleSessionColor
import com.aila.companion.android.ui.theme.NfcTokenColor
import com.aila.companion.android.ui.theme.QrAccessColor
import com.aila.companion.domain.usecases.PairingUseCase
import org.koin.compose.koinInject

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(
    pairingUseCase: PairingUseCase = koinInject()
) {
    val pairingState = remember { pairingUseCase.getPairingState() }

    Scaffold(
        topBar = {
            TopAppBar(title = { Text("Settings") })
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp)
        ) {
            // Connection status
            SectionLabel("Connection")
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            ) {
                ListItem(
                    headlineContent = { Text("Status") },
                    supportingContent = {
                        Text(
                            if (pairingState.isPaired) "Connected" else "Not connected",
                            fontWeight = FontWeight.Medium,
                            color = if (pairingState.isPaired)
                                MaterialTheme.colorScheme.primary
                            else
                                MaterialTheme.colorScheme.error
                        )
                    },
                    leadingContent = {
                        Icon(
                            if (pairingState.isPaired) Icons.Default.Cloud else Icons.Default.CloudOff,
                            contentDescription = null,
                            tint = if (pairingState.isPaired)
                                MaterialTheme.colorScheme.primary
                            else
                                MaterialTheme.colorScheme.error
                        )
                    }
                )
            }

            Spacer(Modifier.height(24.dp))

            // Device info
            SectionLabel("Device Information")
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            ) {
                Column {
                    SettingsRow("Device ID", pairingState.deviceId ?: "Not paired", Icons.Default.Smartphone)
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    SettingsRow("Platform", "Android", Icons.Default.PhoneAndroid)
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    SettingsRow("Device", "${Build.MANUFACTURER} ${Build.MODEL}", Icons.Default.Devices)
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    SettingsRow("Android Version", "${Build.VERSION.RELEASE} (API ${Build.VERSION.SDK_INT})", Icons.Default.Android)
                }
            }

            Spacer(Modifier.height(24.dp))

            // Features
            SectionLabel("Features")
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            ) {
                Column {
                    FeatureRow(
                        icon = Icons.Default.Nfc,
                        iconColor = NfcTokenColor,
                        title = "NFC",
                        description = "Host Card Emulation for door access"
                    )
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    FeatureRow(
                        icon = Icons.Default.Bluetooth,
                        iconColor = BleSessionColor,
                        title = "Bluetooth",
                        description = "BLE for smart lock access"
                    )
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    FeatureRow(
                        icon = Icons.Default.QrCode2,
                        iconColor = QrAccessColor,
                        title = "QR Codes",
                        description = "Rotating QR for gate access"
                    )
                }
            }

            Spacer(Modifier.height(24.dp))

            // App info
            SectionLabel("About")
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            ) {
                Column {
                    SettingsRow("Version", "0.1.0", Icons.Default.Info)
                    HorizontalDivider(modifier = Modifier.padding(start = 56.dp))
                    SettingsRow("Build", "1", Icons.Default.Build)
                }
            }

            Spacer(Modifier.height(16.dp))
        }
    }
}

@Composable
private fun SectionLabel(text: String) {
    Text(
        text = text,
        style = MaterialTheme.typography.titleSmall,
        fontWeight = FontWeight.SemiBold,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier.padding(start = 4.dp, bottom = 8.dp)
    )
}

@Composable
private fun SettingsRow(label: String, value: String, icon: ImageVector) {
    ListItem(
        headlineContent = { Text(label) },
        supportingContent = {
            Text(
                value,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        },
        leadingContent = {
            Icon(icon, contentDescription = null)
        }
    )
}

@Composable
private fun FeatureRow(
    icon: ImageVector,
    iconColor: Color,
    title: String,
    description: String
) {
    ListItem(
        headlineContent = {
            Text(title, fontWeight = FontWeight.Medium)
        },
        supportingContent = { Text(description) },
        leadingContent = {
            Box(
                modifier = Modifier
                    .size(32.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(iconColor.copy(alpha = 0.15f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    icon,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp),
                    tint = iconColor
                )
            }
        }
    )
}
