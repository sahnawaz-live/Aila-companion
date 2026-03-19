package com.aila.companion.android.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.*
import androidx.navigation.navArgument
import com.aila.companion.android.ui.pairing.PairingScreen
import com.aila.companion.android.ui.passdetail.PassDetailScreen
import com.aila.companion.android.ui.qr.QRDisplayScreen
import com.aila.companion.android.ui.settings.SettingsScreen
import com.aila.companion.android.ui.wallet.WalletScreen

sealed class Screen(val route: String, val title: String) {
    data object Wallet : Screen("wallet", "Wallet")
    data object Pairing : Screen("pairing", "Pair")
    data object Settings : Screen("settings", "Settings")
    data object PassDetail : Screen("pass/{passId}", "Pass Detail") {
        fun createRoute(passId: String) = "pass/$passId"
    }
    data object QRDisplay : Screen("qr/{codeId}", "QR Code") {
        fun createRoute(codeId: String) = "qr/$codeId"
    }
}

@Composable
fun AppNavigation() {
    val navController = rememberNavController()
    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentDestination = navBackStackEntry?.destination

    val bottomBarScreens = listOf(Screen.Wallet, Screen.Pairing, Screen.Settings)
    val showBottomBar = bottomBarScreens.any {
        currentDestination?.hierarchy?.any { dest -> dest.route == it.route } == true
    }

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar {
                    bottomBarScreens.forEach { screen ->
                        NavigationBarItem(
                            icon = {
                                Icon(
                                    when (screen) {
                                        Screen.Wallet -> Icons.Default.AccountBalanceWallet
                                        Screen.Pairing -> Icons.Default.Link
                                        Screen.Settings -> Icons.Default.Settings
                                        else -> Icons.Default.Home
                                    },
                                    contentDescription = screen.title
                                )
                            },
                            label = { Text(screen.title) },
                            selected = currentDestination?.hierarchy?.any {
                                it.route == screen.route
                            } == true,
                            onClick = {
                                navController.navigate(screen.route) {
                                    popUpTo(navController.graph.findStartDestination().id) {
                                        saveState = true
                                    }
                                    launchSingleTop = true
                                    restoreState = true
                                }
                            }
                        )
                    }
                }
            }
        }
    ) { innerPadding ->
        NavHost(
            navController = navController,
            startDestination = Screen.Wallet.route,
            modifier = Modifier.padding(innerPadding)
        ) {
            composable(Screen.Wallet.route) {
                WalletScreen(
                    onPassClick = { passId ->
                        navController.navigate(Screen.PassDetail.createRoute(passId))
                    }
                )
            }
            composable(Screen.Pairing.route) {
                PairingScreen()
            }
            composable(Screen.Settings.route) {
                SettingsScreen()
            }
            composable(
                Screen.PassDetail.route,
                arguments = listOf(navArgument("passId") { type = NavType.StringType })
            ) { backStackEntry ->
                val passId = backStackEntry.arguments?.getString("passId") ?: return@composable
                PassDetailScreen(
                    passId = passId,
                    onShowQR = { codeId ->
                        navController.navigate(Screen.QRDisplay.createRoute(codeId))
                    },
                    onBack = { navController.popBackStack() }
                )
            }
            composable(
                Screen.QRDisplay.route,
                arguments = listOf(navArgument("codeId") { type = NavType.StringType })
            ) { backStackEntry ->
                val codeId = backStackEntry.arguments?.getString("codeId") ?: return@composable
                QRDisplayScreen(
                    codeId = codeId,
                    onBack = { navController.popBackStack() }
                )
            }
        }
    }
}
