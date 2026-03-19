package com.aila.companion.di

import com.aila.companion.data.local.TokenStorage
import org.koin.android.ext.koin.androidContext
import org.koin.dsl.module

actual val platformModule = module {
    single { TokenStorage(androidContext()) }
}
