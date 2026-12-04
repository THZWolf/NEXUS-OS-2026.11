import socket, time, sys, re

HOST = '127.0.0.1'
PORT = 2323
LOG = r'C:\Users\Salles\AppData\Local\Temp\opencode\nexus-serial.log'

def log(msg):
    ts = time.strftime('%H:%M:%S')
    line = f'[{ts}] {msg}'
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8', errors='replace') as f:
        f.write(line + '\n')

def read_available(s, timeout=2):
    s.settimeout(timeout)
    buf = b''
    end = time.time() + timeout
    while time.time() < end:
        try:
            chunk = s.recv(4096)
            if chunk:
                buf += chunk
                end = time.time() + 0.5  # extend on data
        except socket.timeout:
            break
        except Exception:
            break
    return buf.decode('utf-8', errors='replace')

def send_line(s, text):
    log(f'>>> {text}')
    s.sendall((text + '\n').encode())

def wait_for(s, patterns, total_timeout=300):
    deadline = time.time() + total_timeout
    acc = ''
    while time.time() < deadline:
        chunk = read_available(s, timeout=3)
        if chunk:
            acc += chunk
            # keep tail
            tail = acc[-4000:]
            for p in patterns:
                if re.search(p, tail, re.I|re.M):
                    return p, tail
        # small sleep to avoid tight loop
    return None, acc[-4000:]

def main():
    # wait for port to be ready
    log('Waiting for serial port...')
    for i in range(120):
        try:
            s = socket.create_connection((HOST, PORT), timeout=5)
            break
        except Exception as e:
            if i % 10 == 0:
                log(f'  not ready: {e}')
            time.sleep(2)
    else:
        log('FAILED: could not connect to serial port')
        sys.exit(1)

    log('Connected to serial console')
    s.settimeout(3)
    time.sleep(2)
    # nudge
    s.sendall(b'\n')

    # Wait for login prompt or shell prompt
    pat, tail = wait_for(s, [r'login:\s*$', r'nexus@[\w-]+:[^$#]*[$#]\s*$', r'root@[\w-]+:[^$#]*#\s*$', r'~\s*[$#]\s*$'], total_timeout=360)
    log(f'Matched: {pat}')
    log('--- TAIL ---')
    log(tail[-1000:])
    log('--- END TAIL ---')

    if pat is None:
        # try sending enter a few times
        for _ in range(5):
            send_line(s, '')
            time.sleep(2)
        pat, tail = wait_for(s, [r'login:\s*$', r'nexus@[\w-]+:[^$#]*[$#]\s*$', r'root@[\w-]+:[^$#]*#\s*$'], total_timeout=60)
        log(f'Matched2: {pat}')
        log(tail[-1000:])

    if pat and 'login' in pat.lower():
        send_line(s, 'nexus')
        time.sleep(2)
        pat2, tail2 = wait_for(s, [r'Password:', r'nexus@[\w-]+:[^$#]*[$#]\s*$', r'root@[\w-]+:[^$#]*#\s*$'], total_timeout=30)
        log(f'After login: {pat2}')
        log(tail2[-500:])
        if pat2 and 'password' in pat2.lower():
            send_line(s, 'nexus')
            time.sleep(2)
            pat3, tail3 = wait_for(s, [r'nexus@[\w-]+:[^$#]*[$#]\s*$', r'root@[\w-]+:[^$#]*#\s*$', r'Login incorrect', r'login:'], total_timeout=30)
            log(f'After password: {pat3}')
            log(tail3[-500:])
            if pat3 and ('incorrect' in (pat3 or '').lower() or pat3 == r'login:'):
                # try root with no password or live
                send_line(s, 'root')
                time.sleep(2)
                pat4, tail4 = wait_for(s, [r'Password:', r'root@[\w-]+:[^$#]*#\s*$'], total_timeout=20)
                log(f'root attempt: {pat4}')
                if pat4 and 'password' in pat4.lower():
                    send_line(s, '')
                    time.sleep(2)
                    pat5, tail5 = wait_for(s, [r'root@[\w-]+:[^$#]*#\s*$', r'login:'], total_timeout=20)
                    log(f'root after blank pw: {pat5}')

    # Now we should be at a shell. Run the install.
    log('=== Running installer ===')
    send_line(s, 'sudo bash /run/live/medium/nexus-bootstrap/nexus-autoinstall.sh /dev/sda')
    time.sleep(3)
    # may get sudo password prompt
    pat, tail = wait_for(s, [r'[Pp]assword', r'NEXUS-INSTALL', r'Instalacao NEXUS OS concluida', r'===', r'root@'], total_timeout=30)
    log(f'installer start: {pat}')
    log(tail[-500:])
    if pat and 'password' in pat.lower():
        send_line(s, 'nexus')
        time.sleep(2)

    # Wait for install completion
    pat, tail = wait_for(s, [r'Instalacao NEXUS OS concluida', r'Reinicie a maquina', r'Installation finished', r'NEXUS-INSTALL.*concluida'], total_timeout=900)
    log(f'installer end: {pat}')
    log(tail[-1500:])

    # reboot
    log('=== Rebooting ===')
    send_line(s, 'sudo reboot')
    time.sleep(5)
    s.close()
    log('Done')

if __name__ == '__main__':
    main()
