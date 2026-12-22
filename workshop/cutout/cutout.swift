// 연주자를 배경에서 분리한다. cutout <job.json>
// job: {"runs": [{"id": 작업 번호, "file": 원본, "out": 폴더, "boxes": [[x, y, w, h], ...], "frames": [원본 프레임 번호, 오름차순]}]}
// 연주자를 좁게 자를수록 악기까지 정확하게 잡는다. box가 여러 개면 결과를 합친다.
// 결과는 1920×1080 회색 PNG. 앞뒤 프레임과 비교해 한 장만 튀는 경계를 없앤다. 표준 출력: 작업 번호, 프레임, 넓이
import AVFoundation
import CoreImage
import Foundation
import ImageIO
import UniformTypeIdentifiers
import Vision

struct Run: Decodable { let id: Int; let file: String; let out: String; let boxes: [[Double]]; let frames: [Int] }
struct Job: Decodable { let runs: [Run] }
let W = 1920, H = 1080, tick = CMTime(value: 1001, timescale: 60000)
let job = try JSONDecoder().decode(Job.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
let context = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull()])
let gate = DispatchSemaphore(value: 8), queue = DispatchQueue(label: "cutout", attributes: .concurrent), lock = NSLock()
var failed: String?

func bytes(_ b: CVPixelBuffer, _ w: Int, _ h: Int) -> [UInt8] {
    var out = [UInt8](repeating: 0, count: w * h)
    let image = CIImage(cvPixelBuffer: b).transformed(by: CGAffineTransform(scaleX: Double(w) / Double(CVPixelBufferGetWidth(b)), y: Double(h) / Double(CVPixelBufferGetHeight(b))))
    out.withUnsafeMutableBytes { context.render(image, toBitmap: $0.baseAddress!, rowBytes: w, bounds: CGRect(x: 0, y: 0, width: w, height: h), format: .R8, colorSpace: nil) }
    return out
}
func cut(_ buffer: CVPixelBuffer, _ boxes: [[Double]]) throws -> [UInt8] {
    var out = [UInt8](repeating: 0, count: W * H); let full = CIImage(cvPixelBuffer: buffer)
    for b in boxes {
        let x = max(0, Int(b[0])), y = max(0, Int(b[1])), w = min(W - x, Int(b[2])), h = min(H - y, Int(b[3])), area = CGRect(x: x, y: H - y - h, width: w, height: h)
        guard let crop = context.createCGImage(full, from: area, format: .RGBA8, colorSpace: CGColorSpaceCreateDeviceRGB()) else { continue }
        let handler = VNImageRequestHandler(cgImage: crop), front = VNGenerateForegroundInstanceMaskRequest(), person = VNGeneratePersonInstanceMaskRequest(); try handler.perform([front, person])
        let a = try front.results?.first.map { bytes(try $0.generateScaledMaskForImage(forInstances: $0.allInstances, from: handler), w, h) }
        let p = try person.results?.first.map { bytes(try $0.generateScaledMaskForImage(forInstances: $0.allInstances, from: handler), w, h) }
        for j in 0..<h { for i in 0..<w {
            let k = j * w + i; var v = Int(a?[k] ?? 0); if let p { v = max(v, min(255, max(0, (Int(p[k]) * 5 - 380) / 2))) }; if v == 0 { continue }
            var edge = 24; if x > 0 { edge = min(edge, i) }; if y > 0 { edge = min(edge, j) }; if x + w < W { edge = min(edge, w - 1 - i) }; if y + h < H { edge = min(edge, h - 1 - j) }   // 자른 경계가 직선으로 보이지 않게 한다
            let o = (y + j) * W + x + i; out[o] = max(out[o], UInt8(v * edge / 24))
        } }
    }
    return out
}
func save(_ m: [UInt8], _ path: URL) throws {
    let temp = path.appendingPathExtension("\(getpid())"), provider = CGDataProvider(data: Data(m) as CFData)!
    let image = CGImage(width: W, height: H, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: W, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: [], provider: provider, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
    guard let dest = CGImageDestinationCreateWithURL(temp as CFURL, UTType.png.identifier as CFString, 1, nil) else { throw NSError(domain: "png", code: 1) }
    CGImageDestinationAddImage(dest, image, nil); guard CGImageDestinationFinalize(dest) else { throw NSError(domain: "png", code: 2) }
    guard rename(temp.path, path.path) == 0 else { throw NSError(domain: "png", code: 3) }
}
for run in job.runs {
    try FileManager.default.createDirectory(atPath: run.out, withIntermediateDirectories: true)
    let asset = AVURLAsset(url: URL(fileURLWithPath: run.file)), track = asset.tracks(withMediaType: .video)[0]
    var i = 0
    while i < run.frames.count && failed == nil {
        var j = i; while j + 1 < run.frames.count && run.frames[j + 1] - run.frames[j] < 60 { j += 1 }
        let list = Array(run.frames[i...j]), slot = Dictionary(uniqueKeysWithValues: list.enumerated().map { ($1, $0) }), group = DispatchGroup()
        var made = [[UInt8]?](repeating: nil, count: list.count), written = 0
        func flush(_ end: Bool) throws {   // 앞뒤 마스크가 모두 준비된 것부터 저장한다
            while written < list.count {
                lock.lock(); let a = made[max(0, written - 1)], b = made[written], c = written + 1 < list.count ? made[written + 1] : made[written]; lock.unlock()
                guard let a, let b, let c else { if end { failed = failed ?? "\(list[written]): 읽지 못한 프레임" }; return }
                var m = b, sum = 0; for k in 0..<W * H where a[k] != b[k] || c[k] != b[k] { m[k] = max(min(a[k], b[k]), min(max(a[k], b[k]), c[k])) }; for k in stride(from: 0, to: W * H, by: 7) { sum += Int(m[k]) }
                let n = list[written], path = URL(fileURLWithPath: String(format: "%@/%06d.png", run.out, n)); print("\(run.id) \(n) \(sum * 7 / 255)")
                group.enter(); queue.async { do { try save(m, path) } catch { lock.lock(); failed = "\(error)"; lock.unlock() }; group.leave() }
                lock.lock(); if written > 0 { made[written - 1] = [] }; lock.unlock(); written += 1
            }
        }
        let reader = try AVAssetReader(asset: asset); reader.timeRange = CMTimeRange(start: CMTimeMultiply(tick, multiplier: Int32(list[0])), end: CMTimeMultiply(tick, multiplier: Int32(list.last! + 1)))
        let output = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange]); output.alwaysCopiesSampleData = false
        reader.add(output); guard reader.startReading() else { fatalError("원본을 읽을 수 없음: \(run.file)") }
        while failed == nil, let sample = output.copyNextSampleBuffer() {
            let n = Int((CMSampleBufferGetPresentationTimeStamp(sample).seconds * 60000 / 1001).rounded()); guard let k = slot[n], let b = CMSampleBufferGetImageBuffer(sample) else { continue }
            gate.wait(); group.enter()
            queue.async { autoreleasepool { do { let m = try cut(b, run.boxes); lock.lock(); made[k] = m; lock.unlock() } catch { lock.lock(); failed = "\(n): \(error)"; lock.unlock() } }; gate.signal(); group.leave() }
            try flush(false)
        }
        group.wait(); try flush(true); group.wait(); i = j + 1
    }
}
if let f = failed { FileHandle.standardError.write("인물 분리 실패 \(f)\n".data(using: .utf8)!); exit(1) }
