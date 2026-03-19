package com.aila.companion.di

import com.aila.companion.data.api.CompanionApi
import com.aila.companion.data.local.TokenStorage
import com.aila.companion.domain.usecases.PairingUseCase
import com.aila.companion.domain.usecases.WalletUseCase
import org.koin.core.module.Module
import org.koin.dsl.module

val sharedModule = module {
    single {
        val tokenStorage = get<TokenStorage>()
        val savedUrl = tokenStorage.getBaseUrl()
        val baseUrl = if (!savedUrl.isNullOrBlank()) savedUrl else DEFAULT_BASE_URL
        CompanionApi(baseUrl = baseUrl)
    }
    factory { WalletUseCase(get(), get()) }
    factory { PairingUseCase(get(), get()) }
}

expect val platformModule: Module

// Default server URL — overridden by user in Pairing screen
// Android emulator: http://10.0.2.2:8000
// iOS simulator: http://localhost:8000
// Physical device: your server's actual URL
const val DEFAULT_BASE_URL = "http://10.0.2.2:8000"
