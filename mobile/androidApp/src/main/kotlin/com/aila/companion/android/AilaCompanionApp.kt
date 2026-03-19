package com.aila.companion.android

import android.app.Application
import com.aila.companion.di.platformModule
import com.aila.companion.di.sharedModule
import org.koin.android.ext.koin.androidContext
import org.koin.core.context.startKoin

class AilaCompanionApp : Application() {
    override fun onCreate() {
        super.onCreate()
        startKoin {
            androidContext(this@AilaCompanionApp)
            modules(sharedModule, platformModule)
        }
    }
}
