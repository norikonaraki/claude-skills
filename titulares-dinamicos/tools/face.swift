import Foundation
import Vision
import CoreImage
let args = CommandLine.arguments
let inDir = args[1]
let files = try! FileManager.default.contentsOfDirectory(atPath: inDir).filter{$0.hasSuffix(".png")}.sorted()
for f in files {
  guard let ci = CIImage(contentsOf: URL(fileURLWithPath: inDir + "/" + f)) else { continue }
  let req = VNDetectFaceLandmarksRequest()
  try! VNImageRequestHandler(ciImage: ci, options: [:]).perform([req])
  let H = ci.extent.height, W = ci.extent.width
  if let r = req.results?.first {
    let b = r.boundingBox
    print(f, Int(b.minX * W), Int((1 - b.maxY) * H), Int(b.maxX * W), Int((1 - b.minY) * H))
  } else { print(f, "none") }
}
