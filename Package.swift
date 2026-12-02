// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "TechPieNativePlugin",
    platforms: [.macOS(.v12), .iOS("15.5"), .watchOS(.v10)],
    products: [.library(name: "TechPieNativePlugin", targets: ["TechPieEcardAuth"])],
    targets: [.binaryTarget(name: "TechPieEcardAuth", path: "ios/Frameworks/TechPieEcardAuth.xcframework")]
)
