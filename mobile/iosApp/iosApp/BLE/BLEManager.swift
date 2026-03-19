import Foundation
import CoreBluetooth

// MARK: - BLE Connection Status

/// Human-readable BLE connection state.
enum BLEConnectionStatus: String {
    case disconnected = "Disconnected"
    case scanning = "Scanning..."
    case connecting = "Connecting..."
    case connected = "Connected"
    case failed = "Connection Failed"

    var isActive: Bool {
        switch self {
        case .connected, .scanning, .connecting: return true
        case .disconnected, .failed: return false
        }
    }
}

// MARK: - BLE Manager

/// Manages CoreBluetooth operations for BLE-based access control.
///
/// This class is an `ObservableObject` so SwiftUI views can observe its state.
/// It handles scanning for Aila-compatible BLE peripherals, connecting, and
/// exchanging access payloads.
///
/// ## Usage
/// ```swift
/// @EnvironmentObject var bleManager: BLEManager
/// bleManager.startScanning()
/// ```
///
/// ## Requirements
/// - `NSBluetoothAlwaysUsageDescription` must be set in Info.plist.
final class BLEManager: NSObject, ObservableObject {

    /// Shared singleton instance for use outside SwiftUI views.
    static let shared = BLEManager()

    // MARK: - Published Properties

    /// Whether the manager is actively scanning for peripherals.
    @Published var isScanning: Bool = false

    /// The currently connected peripheral, if any.
    @Published var connectedPeripheral: CBPeripheral?

    /// Current connection status.
    @Published var connectionStatus: BLEConnectionStatus = .disconnected

    /// List of discovered peripherals.
    @Published var discoveredPeripherals: [CBPeripheral] = []

    /// The last error message, if any.
    @Published var lastError: String?

    // MARK: - Private Properties

    private var centralManager: CBCentralManager!

    /// The Aila BLE service UUID. Peripherals advertise this UUID.
    /// TODO: Replace with the actual Aila service UUID from the hardware spec.
    private let ailaServiceUUID = CBUUID(string: "F0414952-414B-4559-0000-000000000001")

    /// The Aila access characteristic UUID for reading/writing access payloads.
    /// TODO: Replace with the actual characteristic UUID from the hardware spec.
    private let ailaAccessCharacteristicUUID = CBUUID(string: "F0414952-414B-4559-0000-000000000002")

    /// Timeout for scan operations (seconds).
    private let scanTimeout: TimeInterval = 15

    /// Timer to auto-stop scanning after timeout.
    private var scanTimer: Timer?

    // MARK: - Initialization

    override init() {
        super.init()
        centralManager = CBCentralManager(delegate: self, queue: nil)
    }

    // MARK: - Public API

    /// Whether Bluetooth is powered on and available.
    var isBluetoothAvailable: Bool {
        centralManager.state == .poweredOn
    }

    /// Start scanning for Aila-compatible BLE peripherals.
    func startScanning() {
        guard centralManager.state == .poweredOn else {
            lastError = "Bluetooth is not available. Please enable Bluetooth in Settings."
            connectionStatus = .failed
            return
        }

        stopScanning()
        discoveredPeripherals.removeAll()
        lastError = nil
        isScanning = true
        connectionStatus = .scanning

        centralManager.scanForPeripherals(
            withServices: [ailaServiceUUID],
            options: [CBCentralManagerScanOptionAllowDuplicatesKey: false]
        )

        // Auto-stop after timeout.
        scanTimer = Timer.scheduledTimer(withTimeInterval: scanTimeout, repeats: false) { [weak self] _ in
            self?.stopScanning()
            if self?.discoveredPeripherals.isEmpty == true {
                self?.lastError = "No Aila devices found nearby."
            }
        }
    }

    /// Stop scanning for peripherals.
    func stopScanning() {
        centralManager.stopScan()
        scanTimer?.invalidate()
        scanTimer = nil
        isScanning = false

        if connectionStatus == .scanning {
            connectionStatus = .disconnected
        }
    }

    /// Connect to a specific peripheral.
    func connect(to peripheral: CBPeripheral) {
        stopScanning()
        connectionStatus = .connecting
        lastError = nil
        centralManager.connect(peripheral, options: nil)
    }

    /// Disconnect from the current peripheral.
    func disconnect() {
        if let peripheral = connectedPeripheral {
            centralManager.cancelPeripheralConnection(peripheral)
        }
        connectedPeripheral = nil
        connectionStatus = .disconnected
    }
}

// MARK: - CBCentralManagerDelegate

extension BLEManager: CBCentralManagerDelegate {

    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn:
            lastError = nil
        case .poweredOff:
            lastError = "Bluetooth is turned off."
            connectionStatus = .disconnected
            isScanning = false
        case .unauthorized:
            lastError = "Bluetooth access is not authorized. Please grant permission in Settings."
            connectionStatus = .disconnected
        case .unsupported:
            lastError = "Bluetooth Low Energy is not supported on this device."
            connectionStatus = .disconnected
        default:
            break
        }
    }

    func centralManager(
        _ central: CBCentralManager,
        didDiscover peripheral: CBPeripheral,
        advertisementData: [String: Any],
        rssi RSSI: NSNumber
    ) {
        // Avoid duplicates.
        if !discoveredPeripherals.contains(where: { $0.identifier == peripheral.identifier }) {
            discoveredPeripherals.append(peripheral)
        }
    }

    func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        connectedPeripheral = peripheral
        connectionStatus = .connected
        peripheral.delegate = self
        peripheral.discoverServices([ailaServiceUUID])
    }

    func centralManager(
        _ central: CBCentralManager,
        didFailToConnect peripheral: CBPeripheral,
        error: Error?
    ) {
        connectionStatus = .failed
        lastError = error?.localizedDescription ?? "Failed to connect."
        connectedPeripheral = nil
    }

    func centralManager(
        _ central: CBCentralManager,
        didDisconnectPeripheral peripheral: CBPeripheral,
        error: Error?
    ) {
        if connectedPeripheral?.identifier == peripheral.identifier {
            connectedPeripheral = nil
            connectionStatus = .disconnected
        }
    }
}

// MARK: - CBPeripheralDelegate

extension BLEManager: CBPeripheralDelegate {

    func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        guard error == nil else {
            lastError = "Service discovery failed: \(error!.localizedDescription)"
            return
        }

        if let services = peripheral.services {
            for service in services where service.uuid == ailaServiceUUID {
                peripheral.discoverCharacteristics(
                    [ailaAccessCharacteristicUUID],
                    for: service
                )
            }
        }
    }

    func peripheral(
        _ peripheral: CBPeripheral,
        didDiscoverCharacteristicsFor service: CBService,
        error: Error?
    ) {
        guard error == nil else {
            lastError = "Characteristic discovery failed: \(error!.localizedDescription)"
            return
        }

        // TODO: Read/subscribe to the access characteristic for real access control.
        // For now, this is a working stub that discovers the characteristic.
        if let characteristics = service.characteristics {
            for characteristic in characteristics where characteristic.uuid == ailaAccessCharacteristicUUID {
                peripheral.readValue(for: characteristic)
                peripheral.setNotifyValue(true, for: characteristic)
            }
        }
    }

    func peripheral(
        _ peripheral: CBPeripheral,
        didUpdateValueFor characteristic: CBCharacteristic,
        error: Error?
    ) {
        guard error == nil else {
            lastError = "Read failed: \(error!.localizedDescription)"
            return
        }

        // TODO: Process the access payload from the characteristic value.
        if let data = characteristic.value {
            let _ = data  // Process payload here in production.
        }
    }
}
