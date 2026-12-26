// vision_ocr IMG… : read page images with macOS Vision (French, accurate). Writes IMG's text lines as JSON [[x,y,w,h,text],…] beside raw/proof/vision/NAME.json
import Foundation; import Vision; import AppKit
let out = CommandLine.arguments[1]
let imgs = Array(CommandLine.arguments.dropFirst(2))
DispatchQueue.concurrentPerform(iterations: imgs.count) { i in
  let p = imgs[i]; let name = ((p as NSString).lastPathComponent as NSString).deletingPathExtension
  let o = out + "/" + name + ".json"; if FileManager.default.fileExists(atPath: o) { return }
  guard let im = NSImage(contentsOfFile: p), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("bad", p); return }
  let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.recognitionLanguages = ["fr-FR"]; r.usesLanguageCorrection = false
  try? VNImageRequestHandler(cgImage: cg).perform([r])
  let L = (r.results ?? []).compactMap { b -> [Any]? in guard let t = b.topCandidates(1).first else { return nil }
    let q = b.boundingBox; return [q.minX, 1 - q.maxY, q.width, q.height, t.string] }
  try? JSONSerialization.data(withJSONObject: L).write(to: URL(fileURLWithPath: o))
}
