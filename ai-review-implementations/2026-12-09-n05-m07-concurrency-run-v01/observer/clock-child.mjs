// Fixed authored local child: IPC only, no product imports or external probes.
process.on('message',message=>{
 if(message?.event==='clock.request')process.send({event:'clock.reply',nonce:message.nonce,sequence:message.sequence,child_pid:process.pid,parent_pid:process.ppid,child_ns:process.hrtime.bigint().toString()});
 else if(message?.event==='clock.finish')process.disconnect();
 else throw new Error('Unexpected synthetic clock request');
});
