import Foundation
import Vision
import CoreImage
import AppKit
let args = CommandLine.arguments
let inDir = args[1], outDir = args[2]
let fm = FileManager.default
let files = try! fm.contentsOfDirectory(atPath: inDir).filter{$0.hasSuffix(".png")}.sorted()
let ctx = CIContext()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in files {
  let url = URL(fileURLWithPath: inDir + "/" + f)
  guard let ci = CIImage(contentsOf: url) else { continue }
  let h = VNImageRequestHandler(ciImage: ci, options: [:])
  try! h.perform([req])
  guard let pb = req.results?.first?.pixelBuffer else { continue }
  var m = CIImage(cvPixelBuffer: pb)
  let sx = ci.extent.width / m.extent.width, sy = ci.extent.height / m.extent.height
  m = m.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
  let cg = ctx.createCGImage(m, from: ci.extent, format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())!
  let rep = NSBitmapImageRep(cgImage: cg)
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: outDir + "/" + f))
}
print("ok", files.count)
