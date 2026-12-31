import AVFoundation
import AppKit
let a=AVURLAsset(url:URL(fileURLWithPath:CommandLine.arguments[1]))
let out=CommandLine.arguments[2], n=Int(CommandLine.arguments[3])!, cols=Int(CommandLine.arguments[4])!, w=Double(CommandLine.arguments[5])!
let t0=Double(CommandLine.arguments[6])!, t1a=Double(CommandLine.arguments[7])!
let sem=DispatchSemaphore(value:0)
Task{ let d=try await a.load(.duration).seconds; let tr=try await a.loadTracks(withMediaType:.video)[0]; let sz=try await tr.load(.naturalSize)
 let t1=t1a<0 ? d:t1a
 print("dur",d,"size",sz)
 let g=AVAssetImageGenerator(asset:a); g.appliesPreferredTrackTransform=true; g.maximumSize=CGSize(width:w,height:w*3); g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
 var ims:[CGImage]=[]
 for i in 0..<n { let t=t0+(t1-t0)*(Double(i)+0.5)/Double(n); ims.append(try await g.image(at:CMTime(seconds:t,preferredTimescale:600)).image) }
 let iw=ims[0].width, ih=ims[0].height, rows=(n+cols-1)/cols
 let c=CGContext(data:nil,width:iw*cols,height:ih*rows,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 for (i,m) in ims.enumerated(){ c.draw(m,in:CGRect(x:(i%cols)*iw,y:(rows-1-i/cols)*ih,width:iw,height:ih)) }
 let r=NSBitmapImageRep(cgImage:c.makeImage()!); try r.representation(using:.jpeg,properties:[.compressionFactor:0.8])!.write(to:URL(fileURLWithPath:out)); sem.signal() }
sem.wait()
