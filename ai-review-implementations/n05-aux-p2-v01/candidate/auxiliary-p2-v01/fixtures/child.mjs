// Authored local child. No network, credentials, workers or descendant creation.
const mode=process.argv[2];
if(mode==='exit-zero')process.exitCode=0;
else if(mode==='exit-19')process.exitCode=19;
else if(mode==='hold'){
 process.stdout.write('P2_CHILD_READY\n');
 setInterval(()=>{},1000);
}else throw new Error('P2_UNKNOWN_LOCAL_CHILD_MODE');
