#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jua_packet.py —— 极域课堂管理系统 V6.0 学生端 COMD 报文（UDP 4705）结构与字段标注工具
仅用于协议解析/取证/教学。本工具只解析，不发送任何报文。

用法:
    python jua_packet.py                 # 解析 main.py 内置的 4 个模板报文
    python jua_packet.py -f main.py      # 指定 Jua 仓库 main.py
    python jua_packet.py --hex 444d4f43...   # 解析任意抓包十六进制串

坐标系: 所有偏移均为 UDP payload 内的字节偏移；多字节整数除注明外均为小端。
"""
import argparse, struct, sys, textwrap

# ---------------------------------------------------------------- 模板提取
def load_templates(path):
    src = open(path, encoding="utf-8").read()
    s, e = src.index("store = ["), src.index("basicCMD")
    ns = {}
    exec(src[s:e], ns)
    return [bytes(x) for x in ns["store"]]

NAMES = ["msg   (store[0] 发送消息)", "cmd   (store[1] 执行程序)",
         "reboot(store[2] 重启)", "shutdown(store[3] 关机)"]

# ---------------------------------------------------------------- 字段表
# (offset, size, 名称, 说明)
def layout(p):
    n = len(p)
    u16 = lambda o: struct.unpack_from("<H", p, o)[0]
    u32 = lambda o: struct.unpack_from("<I", p, o)[0]
    cmd = u16(0x34)
    F = [
        (0x00, 4, "magic", "'COMD'(线上字节 44 4d 4f 43；按 u32 读为 0x434F4D44)"),
        (0x04, 4, "version", "0x%08X 固定" % u32(0x04)),
        (0x08, 4, "len_outer", "%d = 包长(%d) - 28" % (u32(0x08), n)),
        (0x0C, 16, "guid", "事务 GUID，模板值 %s（每次会话都会变，但学生端不校验）" % p[0x0C:0x1C].hex()),
        (0x1C, 4, "const_4E20", "0x%04X=20000 常量" % u16(0x1C)),
        (0x20, 4, "sender_ip", "%d.%d.%d.%d（发送方 IP，明文，不参与鉴权）" % tuple(p[0x20:0x24])),
        (0x24, 4, "len_mid1", "%d = 包长 - 41" % u32(0x24)),
        (0x28, 4, "len_mid2", "%d = 包长 - 41（与上字段冗余）" % u32(0x28)),
        (0x2C, 4, "buf_hint", "%d（缓冲区容量提示，非包长）" % u32(0x2C)),
        (0x30, 4, "seq/flags", "%d" % u32(0x30)),
        (0x34, 2, "cmd_id", "%d  ← 命令号(5 消息 / 15 执行程序 / 19 重启 / 20 关机)" % cmd),
        (0x36, 2, "cmd_flags", "0x%04X（0x1000 只出现在关机/重启）" % u16(0x36)),
    ]
    return F

def payload_note(p):
    cmd = struct.unpack_from("<H", p, 0x34)[0]
    if cmd == 5:
        txt = p[0x38:].decode("utf-16-le", "replace").split("\x00")[0]
        return "0x38 起: UTF-16LE 消息正文（模板为空）; 0x2C 声明 2048 字节容量"
    if cmd == 15:
        path = p[0x3C:0x3C+512].decode("utf-16-le", "replace").split("\x00")[0]
        args = p[0x23C:].decode("utf-16-le", "replace").split("\x00")[0]
        return ("0x38: u32 参数个数=%d | 0x3C: 512 字节 exe 路径槽 = %r | "
                "0x23C: 参数字符串槽 = %r（main.py 在 0x242 处追加用户命令）"
                % (struct.unpack_from("<I", p, 0x38)[0], path, args))
    return ("0x38: u32=%d | 0x3C: u32=%d | 0x40: u32=%d | 0x44..0x59: 22 字节固定块 "
            "(跨两次独立抓包一致) | 其余 0 填充"
            % (struct.unpack_from("<I", p, 0x38)[0],
               struct.unpack_from("<I", p, 0x3C)[0],
               struct.unpack_from("<I", p, 0x40)[0]))

def hexdump(b, base=0):
    out = []
    for i in range(0, len(b), 16):
        c = b[i:i+16]
        out.append("%04x  %-47s  %s" % (base + i, " ".join("%02x" % x for x in c),
                                        "".join(chr(x) if 32 <= x < 127 else "." for x in c)))
    return "\n".join(out)

def report(p, name=""):
    print("=" * 78)
    print("%s  长度=%d (0x%x)" % (name, len(p), len(p)))
    print("-" * 78)
    print("%-6s %-4s %-10s %s" % ("偏移", "长度", "字段", "取值 / 说明"))
    for off, sz, fld, desc in layout(p):
        print("%-6s %-4s %-10s %s" % ("0x%02X" % off, sz, fld, desc))
    print("-" * 78)
    print("载荷: " + payload_note(p))
    print()
    print(hexdump(p[:0x60]))
    if len(p) > 0x60:
        print("   ...")
        print(hexdump(p[max(0x60, len(p)-48):]))
    print()

def main():
    ap = argparse.ArgumentParser(description="极域 V6.0 COMD 报文解析（只读，不发包）")
    ap.add_argument("-f", "--file", default=r"main.py")
    ap.add_argument("--hex", help="十六进制串（可含空格/换行）")
    a = ap.parse_args()
    if a.hex:
        report(bytes.fromhex(a.hex.replace(" ", "").replace("\n", "")), "自定义报文")
        return
    for n, p in zip(NAMES, load_templates(a.file)):
        report(p, n)

if __name__ == "__main__":
    main()
