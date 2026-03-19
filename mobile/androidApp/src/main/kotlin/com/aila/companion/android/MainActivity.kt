package com.aila.companion.android

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.aila.companion.android.navigation.AppNavigation
import com.aila.companion.android.ui.theme.AilaCompanionTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            AilaCompanionTheme {
                AppNavigation()
            }
        }
    }
}
