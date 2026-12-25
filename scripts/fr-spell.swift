// Reads words (one per line) on stdin; prints those the macOS French dictionary accepts.
import AppKit
let c = NSSpellChecker.shared
guard c.availableLanguages.contains("fr") else { FileHandle.standardError.write("no French dictionary\n".data(using: .utf8)!); exit(1) }
while let w = readLine() {
  let r = c.checkSpelling(of: w, startingAt: 0, language: "fr", wrap: false, inSpellDocumentWithTag: 0, wordCount: nil)
  if r.length == 0 { print(w) }
}
