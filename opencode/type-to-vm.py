import subprocess, sys, time

VBM = r'C:\Program Files\Oracle\VBoxManage.exe'
VM = sys.argv[sys.argv.index('--vm')+1] if '--vm' in sys.argv else 'NEXUS-NEW'

# US keyboard scancodes (make, break)
SC = {
    'a':('1e','9e'),'b':('30','b0'),'c':('2e','ae'),'d':('20','a0'),'e':('12','92'),
    'f':('21','a1'),'g':('22','a2'),'h':('23','a3'),'i':('17','97'),'j':('24','a4'),
    'k':('25','a5'),'l':('26','a6'),'m':('32','b2'),'n':('31','b1'),'o':('18','98'),
    'p':('19','99'),'q':('10','90'),'r':('13','93'),'s':('1f','9f'),'t':('14','94'),
    'u':('16','96'),'v':('2f','af'),'w':('11','91'),'x':('2d','ad'),'y':('15','95'),
    'z':('2c','ac'),
    '1':('02','82'),'2':('03','83'),'3':('04','84'),'4':('05','85'),'5':('06','86'),
    '6':('07','87'),'7':('08','88'),'8':('09','89'),'9':('0a','8a'),'0':('0b','8b'),
    ' ':('39','b9'),'\n':('1c','9c'),'-':('0c','8c'),'=':('0d','8d'),
    '/':('35','b5'),'.':('34','b4'),',':('33','b3'),';':('27','a7'),
    "'":('28','a8'),'[':('1a','9a'),']':('1b','9b'),'\\':('2b','ab'),
    '`':('29','a9'),
}
SHIFT = {
    ':':('27','a7'), '_':('0c','8c'), '+':('0d','8d'), '"':('28','a8'),
    '?':('35','b5'), '>':('34','b4'), '<':('33','b3'), '|':('2b','ab'),
    '!':('02','82'),'@':('03','83'),'#':('04','84'),'$':('05','85'),'%':('06','86'),
    '^':('07','87'),'&':('08','88'),'*':('09','89'),'(':('0a','8a'),')':('0b','8b'),
    '{':('1a','9a'),'}':('1b','9b'),'~':('29','a9'),
}

def send_scancodes(codes):
    cmd = [VBM, 'controlvm', VM, 'keyboardputscancode'] + codes
    subprocess.run(cmd, check=False, capture_output=True)

def type_string(s, delay=0.02):
    for ch in s:
        if ch in SC:
            make, brk = SC[ch]
            send_scancodes([make, brk])
        elif ch in SHIFT:
            make, brk = SHIFT[ch]
            send_scancodes(['2a', make, brk, 'aa'])  # LShift
        elif ch.isupper():
            lc = ch.lower()
            if lc in SC:
                make, brk = SC[lc]
                send_scancodes(['2a', make, brk, 'aa'])
        else:
            continue
        time.sleep(delay)

if __name__ == '__main__':
    text = sys.argv[1] if len(sys.argv) > 1 else ''
    if text == '--key':
        send_scancodes(sys.argv[2:])
    elif text == '--file':
        with open(sys.argv[2], 'r', encoding='utf-8') as f:
            type_string(f.read())
    else:
        type_string(text)
