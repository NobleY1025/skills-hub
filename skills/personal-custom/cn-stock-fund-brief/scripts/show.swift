import Foundation
import AppKit
import CoreImage
if CommandLine.arguments.count != 2 {exit(1)}
let data = try Data(contentsOf: URL(fileURLWithPath:CommandLine.arguments[1]))
let res = try JSONSerialization.jsonObject(with:data) as! [String:Any]
guard let url = res["authUrl"] as? String, let components = URLComponents(string:url), components.scheme == "https", ["dl.dfcfs.com","ai-saas.eastmoney.com","ai.eastmoney.com"].contains(components.host ?? ""), components.user == nil, components.password == nil else {exit(1)}
let generator = CIFilter(name:"CIQRCodeGenerator")!
generator.setValue(Data(url.utf8),forKey:"inputMessage")
generator.setValue("M",forKey:"inputCorrectionLevel")
let qr = generator.outputImage!
let scale = CGFloat(Int(340 / qr.extent.width))
let scaled = qr.transformed(by: CGAffineTransform(scaleX: scale,y: scale))
let context = CIContext(options:[.useSoftwareRenderer: true])
guard let cg = context.createCGImage(scaled,from:scaled.extent) else {exit(1)}
let image = NSImage(cgImage:cg,size:scaled.extent.size)
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let panel = NSAlert()
panel.messageText = "东方财富妙想 · 个人投资助手授权"
panel.informativeText = "请用手机扫描二维码，核实是东方财富妙想的 API 授权后再确认。若要求购买、订阅或付费，请停止。\n授权码仅供本人使用，请勿转发。完成后请在对话里回复“已授权”。"
let pad:CGFloat=40
let view = NSView(frame:NSRect(x:0,y:0,width:image.size.width+pad*2,height:image.size.height+pad*2))
view.wantsLayer=true
view.layer?.backgroundColor=NSColor.white.cgColor
let iv=NSImageView(frame:NSRect(x:pad,y:pad,width:image.size.width,height:image.size.height))
iv.image=image
iv.imageScaling = .scaleNone
view.addSubview(iv)
panel.accessoryView=view
panel.addButton(withTitle:"关闭二维码")
panel.window.level = .floating
app.activate(ignoringOtherApps:true)
panel.runModal()
