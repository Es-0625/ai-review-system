"""Run an explicit command once and preserve raw output; never retries or overwrites."""
from pathlib import Path
import subprocess,sys,json,threading
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parents[1]
if len(sys.argv)<5:raise SystemExit('label cwd executable [args...] required')
label,cwd=sys.argv[1:3]
if not label.replace('-','').isalnum():raise SystemExit('Invalid label')
record=root/'records'/label
record.mkdir()
command=sys.argv[3:]
(record/'invocation.json').write_text(json.dumps({'command':command,'cwd':str((root/cwd).resolve()),'attempts':1,'stop_control':'Create stop.request in this record directory to send the runner its stop command.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (record/'stdout.txt').open('xb') as out,(record/'stderr.txt').open('xb') as err:
    proc=subprocess.Popen(command,cwd=(root/cwd).resolve(),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    def pump(source,target,display):
        for line in iter(source.readline,b''):
            target.write(line);target.flush()
            if display:print(line.decode('utf-8',errors='replace').rstrip(),flush=True)
    threads=[threading.Thread(target=pump,args=(proc.stdout,out,True)),threading.Thread(target=pump,args=(proc.stderr,err,True))]
    for thread in threads:thread.start()
    stop_sent=False
    try:
        while True:
            if (record/'stop.request').exists() and not stop_sent:
                proc.stdin.write(b'stop\n');proc.stdin.flush();stop_sent=True
            try:
                exit_code=proc.wait(timeout=0.5);break
            except subprocess.TimeoutExpired:pass
    except KeyboardInterrupt:
        proc.stdin.write(b'stop\n');proc.stdin.flush();exit_code=proc.wait()
    for thread in threads:thread.join()
(record/'result.json').write_text(json.dumps({'exit_code':exit_code,'automatic_retries':0,'stop_sent':stop_sent,'stdout':'stdout.txt','stderr':'stderr.txt'},indent=2)+'\n',encoding='utf-8')
raise SystemExit(exit_code)
