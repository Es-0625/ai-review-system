"""Identity acquisition diagnostics. Null membership means not established."""
def acquire(api,pid,job,clock,hash_image,notification_ms,defer_hash=False):
    trace={'schema_version':'N05-PROCESS-IDENTITY-TRACE-0.1','notification_ms':notification_ms,'steps':{}}
    def call(name,args,redact=False):
        start=clock()
        value,error=api[name](*args)
        end=clock()
        ok=value is not None
        trace['steps'][name]={'status':'succeeded' if ok else 'failed','start_ms':start,'end_ms':end,
            'elapsed_ms':end-start,'win32_error':None if ok else error,
            'value':bool(value) if redact else value}
        return value
    handle=call('OpenProcess',(pid,),True)
    image=member=creation=None
    if handle is not None:
        image=call('QueryFullProcessImageNameW',(handle,))
        member=call('IsProcessInJob',(handle,job))
        creation=call('GetProcessTimes',(handle,))
    else:
        for name in ['QueryFullProcessImageNameW','IsProcessInJob','GetProcessTimes']:
            trace['steps'][name]={'status':'not_called','reason':'process_handle_unavailable',
                'start_ms':None,'end_ms':None,'elapsed_ms':None,'win32_error':None,'value':None}
    if defer_hash:
        identity={'status':'pending','source':'process_handle_and_file_sha256','canonical_path':None,'sha256':None}
        trace['image_hash']={'status':'deferred_until_job_settled','start_ms':None,'end_ms':None,'elapsed_ms':None}
        trace['completed_ms']=clock()
    else:
        start=clock();identity=hash_image(image);end=clock()
        trace['image_hash']={'start_ms':start,'end_ms':end,'elapsed_ms':end-start,'status':identity['status']}
        trace['completed_ms']=end
    return handle,image,{'in_owned_job':member,'creation_filetime':creation,'image_identity':identity,'identity_trace':trace}

def complete_image_identity(process,clock,hash_image):
    if process['identity_trace']['image_hash']['status']!='deferred_until_job_settled':
        raise ValueError('identity completion must occur exactly once')
    start=clock();identity=hash_image(process['image']);end=clock()
    trace={**process['identity_trace'],'image_hash':{'start_ms':start,'end_ms':end,'elapsed_ms':end-start,'status':identity['status']},'completed_ms':end}
    return {'image_identity':identity,'identity_trace':trace}
