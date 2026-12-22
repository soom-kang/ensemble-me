// 설치된 글꼴의 글자 외곽선을 SVG 경로로 꺼낸다. glyphs <fonts.json> <out.json>
import CoreText
import Foundation

let args = CommandLine.arguments
let fonts = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: args[1]))) as! [String: String]
let chars = Array((32...126).map { Character(UnicodeScalar($0)) }) + Array("’‘“”–—…•·×°♪♫★♥¡¿ÀÁÂÄÇÈÉÊËÍÎÏÑÓÔÖÙÚÛÜàáâäçèéêëíîïñóôöùúûü")
func n(_ v: CGFloat) -> String { let r = (v * 10).rounded() / 10; return r == r.rounded() ? String(Int(r)) : String(Double(r)) }
func glyph(_ font: CTFont, _ s: String) -> CGGlyph? {
    var u = Array(s.utf16), g = [CGGlyph](repeating: 0, count: u.count)
    return CTFontGetGlyphsForCharacters(font, &u, &g, u.count) ? g[0] : nil
}
func width(_ font: CTFont, _ s: String) -> Double {
    let a = NSAttributedString(string: s, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): font, NSAttributedString.Key(kCTLigatureAttributeName as String): 0])
    return CTLineGetTypographicBounds(CTLineCreateWithAttributedString(a), nil, nil, nil)
}
var out: [String: Any] = [:]
for (name, ps) in fonts {
    let font = CTFontCreateWithName(ps as CFString, 1000, nil)
    if (CTFontCopyPostScriptName(font) as String) != ps { FileHandle.standardError.write("글꼴 없음: \(ps)\n".data(using: .utf8)!); continue }
    var glyphs: [String: Any] = [:], kern: [String: Double] = [:], adv: [String: Double] = [:]
    for c in chars {
        let s = String(c); guard let g = glyph(font, s) else { continue }
        var id = g, size = CGSize.zero; CTFontGetAdvancesForGlyphs(font, .horizontal, &id, &size, 1)
        var d = ""
        if let p = CTFontCreatePathForGlyph(font, g, nil) {
            p.applyWithBlock { e in
                let q = e.pointee.points; func pt(_ i: Int) -> String { n(q[i].x) + " " + n(-q[i].y) }
                switch e.pointee.type {
                case .moveToPoint: d += "M" + pt(0)
                case .addLineToPoint: d += "L" + pt(0)
                case .addQuadCurveToPoint: d += "Q" + pt(0) + " " + pt(1)
                case .addCurveToPoint: d += "C" + pt(0) + " " + pt(1) + " " + pt(2)
                case .closeSubpath: d += "Z"
                @unknown default: break
                }
            }
        }
        adv[s] = Double(size.width); glyphs[s] = ["w": Double((size.width * 10).rounded() / 10), "d": d]
    }
    let letters = chars.prefix(95).filter { $0.isLetter || $0 == "." || $0 == "," || $0 == "'" }.map(String.init)
    for a in letters { for b in letters { if let x = adv[a], let y = adv[b] { let k = width(font, a + b) - x - y; if abs(k) > 2 { kern[a + b] = k.rounded() } } } }
    out[name] = ["cap": Double(CTFontGetCapHeight(font)), "x": Double(CTFontGetXHeight(font)), "glyphs": glyphs, "kern": kern]
}
try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]).write(to: URL(fileURLWithPath: args[2]))
