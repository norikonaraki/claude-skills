// Aislamiento de voz con AUSoundIsolation de Apple (procesamiento offline)
import AVFoundation
import AudioToolbox
let args = CommandLine.arguments
let inURL = URL(fileURLWithPath: args[1]), outURL = URL(fileURLWithPath: args[2])
let mix = args.count > 3 ? Float(args[3])! : 100
let file = try! AVAudioFile(forReading: inURL)
let fmt = file.processingFormat
let engine = AVAudioEngine(); let player = AVAudioPlayerNode()
let desc = AudioComponentDescription(componentType: kAudioUnitType_Effect, componentSubType: 0x766f6973 /* vois */, componentManufacturer: kAudioUnitManufacturer_Apple, componentFlags: 0, componentFlagsMask: 0)
let fx = AVAudioUnitEffect(audioComponentDescription: desc)
engine.attach(player); engine.attach(fx)
engine.connect(player, to: fx, format: fmt); engine.connect(fx, to: engine.mainMixerNode, format: fmt)
// parametros disponibles
if let tree = fx.auAudioUnit.parameterTree {
  for p in tree.allParameters {
    print("param", p.identifier, p.displayName, p.minValue, p.maxValue, p.value)
    if p.displayName.lowercased().contains("mix") || p.displayName.lowercased().contains("wet") { p.value = mix }
  }
}
try! engine.enableManualRenderingMode(.offline, format: fmt, maximumFrameCount: 4096)
try! engine.start(); player.scheduleFile(file, at: nil); player.play()
func render() {
let out = try! AVAudioFile(forWriting: outURL, settings: file.fileFormat.settings, commonFormat: fmt.commonFormat, interleaved: fmt.isInterleaved)
let buf = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: engine.manualRenderingMaximumFrameCount)!
let total = file.length + Int64(fmt.sampleRate) // cola extra por latencia
while engine.manualRenderingSampleTime < total {
  let n = AVAudioFrameCount(min(Int64(buf.frameCapacity), total - engine.manualRenderingSampleTime))
  let st = try! engine.renderOffline(n, to: buf)
  if st == .success { try! out.write(from: buf) } else if st == .error { print("error"); break }
}
print("ok", total)
}
render()
