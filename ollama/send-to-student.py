
import socket
import struct
import sys

def send_file_to_student(filepath, target_ip='127.0.0.1', target_port=4705):
    """
    向学生端发送文件的元操作。
    协议：UDP 4705，COMD 包头 0x44 0x4d 0x4f 0x43 0x00 0x00 0x01
    将文件内容作为载荷，用 COMD 0x2A (推送) 标记
    """
    with open(filepath, 'rb') as f:
        file_bytes = f.read()
    
    # COMD 包头：魔数 + 状态码 + 长度
    comd_header = bytes([0x44, 0x4d, 0x4f, 0x43, 0x00, 0x00, 0x01])  # 魔数 + COMD 字段
    
    # 拼接：魔数 + COMD 0x2A(推送) + 文件数据
    payload = comd_header + bytes([0x2A]) + file_bytes
    
    # 构建 UDP 套接字
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # 发送数据
    sock.sendto(payload, (target_ip, target_port))
    print(f"[+] Sent {len(payload)} bytes to {target_ip}:{target_port}")
    
    sock.close()

if __name__ == '__main__':
    if len(sys.argv) >= 3:
        filepath = sys.argv[1]
        target_ip = sys.argv[2]
        target_port = int(sys.argv[3])
        send_file_to_student(filepath, target_ip, target_port)
    else:
        # Default: send to student's default port
        send_file_to_student('example.txt', '127.0.0.1', 4705)
