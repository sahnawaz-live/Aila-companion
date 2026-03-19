package com.aila.companion.di

import com.aila.companion.data.api.CompanionApi
import com.aila.companion.data.local.TokenStorage
import com.aila.companion.domain.usecases.PairingUseCase
import com.aila.companion.domain.usecases.WalletUseCase
import org.koin.core.component.KoinComponent
import org.koin.core.component.get
import org.koin.core.context.startKoin

fun initKoin() {
    startKoin {
        modules(sharedModule, platformModule)
    }
}

class KoinHelper : KoinComponent {
    fun getWalletUseCase(): WalletUseCase = get()
    fun getPairingUseCase(): PairingUseCase = get()
    fun getCompanionApi(): CompanionApi = get()
    fun getTokenStorage(): TokenStorage = get()
}
