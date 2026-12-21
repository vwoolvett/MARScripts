# Module to find and reduce calibrations upon new scan arrival for watchdog
# at APEX. Main function to use is watchdog()

# Initialize watchdog variables
__watchdog_MPL_figure = None





# =============================================================================
# Printing functions
# =============================================================================
def __watchdog_returnlogo(skip=None):
    """
    Returns the logo for print/figure

    @param skip: None, 'above', 'below', or 'both', adds 1 line spacing
    @type skip: None or str
    @returns: watchdog logo string
    """
    watchdog_logo = \
"""====================================================
                            ,
                       ,.  | \\
                      |: \ ; :\\
                      :' ;\| ::\\
                       \ : | `::\\
                       _)  |   `:`.
                     ,' , `.    ;: ;
                   ,' ;:  ;"'  ,:: |_
                  /,   ` .    ;::: |:`-.__
               _,' _o\  ,::.`:' ;  ;   . '
           _,-'           `:.          ;""\,
        ,-'                     ,:         `-;,
        \,                       ;:           ;--._
         `.______,-,----._     ,' ;:        ,/ ,  ,`
                / /,-';'  \     ; `:      ,'/,::.:::
              ,',;-'-'_,--;    ;   :.   ,',',;::::::
             ( /___,-'     `.     ;::,,'o/  ,:::::::
              `'             )    ;:,'o /  ;"-   -::
                             \__ _,'o ,'         ,::
                                ) `--'       ,..::::
                                ; `.        ,:::::::
                                 ;  ``::.    :::::::
====================================================
 _       _____  ______________  ______  ____  ______
| |     / /   |/_  __/ ____/ / / / __ \/ __ \/ ____/
| | /| / / /| | / / / /   / /_/ / / / / / / / / __  
| |/ |/ / ___ |/ / / /___/ __  / /_/ / /_/ / /_/ /  
|__/|__/_/  |_/_/  \____/_/ /_/_____/\____/\____/  
===================================================="""
    if skip != None:
        if str.upper(skip) in ['ABOVE', 'BOTH']:
            watchdog_logo = '\n' + watchdog_logo
        if str.upper(skip) in ['ABOVE', 'BOTH']:
            watchdog_logo += '\n'
    return watchdog_logo





def __watchdog_printlogo():
    """ Prints the logo """
    watchdog_logo = __watchdog_returnlogo()
    print(watchdog_logo)





def __watchdog_announce(text, delimiter='=', skip=None):
    """
    Prints selected text with delimiter lines and optinal spacing

    @param text: text to print
    @type text: str
    @param delimiter: delimiter character, any ASCII
    @type delimiter: str
    @param skip: None, 'above', 'below', or 'both', adds spacing accordingly
    @type skip: None or str
    """
    assert type(text)==str, 'text must be a string'
    mylines = text.split('\n')
    lengths = [len(line) for line in mylines]
    longest = max(lengths)

    mynewlines = []

    # cap & cut
    if longest>80:
        longest = 80
        for lineidx in range(len(mylines)):
            if len(mylines[lineidx])>80:
                mynewlines.append(mylines[lineidx][:80])
            else:
                mynewlines.append(mylines[lineidx])
    else:
        mynewlines = mylines
    
    linetext = delimiter*longest

    if skip != None:
        if str.upper(skip) in ['ABOVE', 'BOTH']:
            print('\n\n\n')

    print(linetext)
    for line in mynewlines:
        print(line)
    print(linetext)

    if skip != None:
        if str.upper(skip) in ['BELOW', 'BOTH']:
            print('\n\n\n')





# =============================================================================
# Timeout handler and NotKIDCalError Exception
# =============================================================================
def __watchdog_timeout_handler(signum, frame):
    raise TimeoutError('Reduction timed out')





class NotKIDCalError(Exception):
    pass





# =============================================================================
# MPL figure functions
# =============================================================================
def __watchdog_figure_ensure(figsize=(10,10)):
    """ Ensures global MPL watchdog figure exists and is ready to plot """

    global __watchdog_MPL_figure
    figtitle = "Global Watchdog MPL Figure"

    # if unassigned
    if __watchdog_MPL_figure==None:
        __watchdog_MPL_figure = plt.figure(figsize=figsize)
        __watchdog_MPL_figure.canvas.set_window_title(figtitle)
        __watchdog_MPL_figure.show()
        plt.pause(0.1)
    
    else:
        # if Window closed, re-create figure and window
        if __watchdog_MPL_figure.canvas.manager.window==None:
            # Close preexisting figures
            plt.close()
            plt.pause(0.1)
            __watchdog_MPL_figure = None
            __watchdog_MPL_figure = plt.figure(figsize=figsize)
            __watchdog_MPL_figure.canvas.set_window_title(figtitle)
            __watchdog_MPL_figure.show()
            plt.pause(0.1)

        # if window available keep using same figure with opened window
        else:
            pass





def __watchdog_figure_update(fig=__watchdog_MPL_figure, pausetime=0.1):
    """
    Updates global MPL figure for watchdog

    @param fig: figure to update
    @type fig: matplotlib figure instance
    @param pausetime: time to pause code and allow update to go through (sec)
    @type pausetime: float
    """
    __watchdog_figure_ensure()
    fig.canvas.draw()
    fig.canvas.flush_events()
    plt.pause(pausetime)





def __watchdog_figure_flash(fig=__watchdog_MPL_figure, text='', fontsize=15,
                            centertext=False,
                            flashcolor='green', offcolor='black', n_flashes=5,
                            flashtime=0.5, backtoblack=True):
    """
    Flashes global MPL watchdog figure with a text, going from flashcolor to
    offcolor n_flashes times, each of which lasts 2*flashtime.

    @param fig: figure to update
    @type fig: matplotlib figure instance
    @param text: Optional text to display centered while flashing
    @type text: str
    @param fontsize: font size for string
    @type fontsize: int
    @param centertext: center text (True) or align to left (False, default)
    @type centertext: bool
    @param flashcolor: 'on' color to flash accepted by matplotlib
    @type flashcolor: str
    @param offcolor: 'off' color when flash if off, accepted by matplotlib
    @type offcolor: str
    @param n_flashes: number of flashes to execute (1 flash = on+off)
    @type n_flashes: int
    @param flashtime: how long each color lasts (seconds, on or off!)
    @type flashtime: float
    @param backtoblack: Whether to leave mpl settings in black at end, def True
    @type backtoblack: bool
    """
    assert type(text)==str, 'text must be a string'
    __watchdog_figure_ensure()

    bbox=dict(
        facecolor='black',
        edgecolor='black',
        linewidth=1,
        boxstyle='square,pad=0.3'
    )

    myfontdict = fontdict={'fontsize':fontsize, 'family': 'monospace'}

    frames = np.arange(n_flashes)
    for frame in frames:
        if frame % 2 == 0:
            color = flashcolor
        else:
            color = offcolor
        fig.clf()
        fig.set_facecolor(color)
        if text!='':
            txt = fig.text(0.5, 0.5, text, bbox=bbox, fontdict=myfontdict,
                           ha='center', va='center', color='white')
            
            if centertext!=True:
                txt.set_multialignment('left')
        __watchdog_figure_update(fig=fig, pausetime=flashtime)

    if backtoblack:
        fig.set_facecolor('black')





def __watchdog_figure_text(fig=__watchdog_MPL_figure, text='', fontsize=15,
                           centertext=False,
                           facecolor='green', duration=10, backtoblack=True):
    """
    Updates global MPL watchdog figure with a text in front of a color
    background for a given duration.

    @param fig: figure to update
    @type fig: matplotlib figure instance
    @param text: optional text to display centered in figure
    @type text: str
    @param fontsize: font size for string
    @type fontsize: int
    @param centertext: center text (True) or align to left (False, default)
    @type centertext: bool
    @param facecolor: background color accepted by matplotlib
    @type facecolor: str
    @param duration: duration of text on figure (seconds)
    @type duration: int/float
    @param backtoblack: Whether to leave mpl settings in black at end, def True
    @type backtoblack: bool
    """
    assert type(text)==str, 'text must be a string'
    __watchdog_figure_ensure()

    bbox=dict(
        facecolor='black',
        edgecolor='black',
        linewidth=1,
        boxstyle='square,pad=0.3'
    )

    myfontdict = fontdict={'fontsize':fontsize, 'family': 'monospace'}

    fig.clf()
    fig.set_facecolor(facecolor)
    if text!='':
        txt = fig.text(0.5, 0.5, text, bbox=bbox, fontdict=myfontdict,
                       ha='center', va='center', color='white')
        if centertext!=True:
            txt.set_multialignment('left')
    __watchdog_figure_update(fig=fig, pausetime=duration)
    
    if backtoblack:
        fig.set_facecolor('black')





# =============================================================================
# PGP figure functions
# =============================================================================
def __watchdog_closePGP():
    """ Closes all PGPlot windows, if any """
    if len(DeviceHandler.DevList)>0:
        DeviceHandler.closeDev('all')





def __watchdog_openPGP():
    """ Opens a PGPlot window in device 1, or selects it if available"""
    if len(DeviceHandler.DevList)==0:
        DeviceHandler.openDev()
    elif len(DeviceHandler.DevList)>1:
        __watchdog_closePGP()
        DeviceHandler.openDev()
    else:
        if DeviceHandler.CurrentDev != 1:
            DeviceHandler.selectDev(1)





# =============================================================================
# blacklist functions
# =============================================================================
def __watchdog_check_blacklist():
    """ Creates hidden watchdog directory and blacklist if non-existent """

    # Create watchdog folder for blacklist and others
    if os.path.exists('./.watchdog')==False:
        os.makedirs('./.watchdog')

    # Create csv header
    if not os.path.exists('./.watchdog/watchdog_blacklist.csv'):
        header  = '# List of calibration scans that have failed\n'
        header += '# in their reduction to avoid reducing them again\n'
        # Leave the following spacing untouched! Allows easy reading
        # of blacklist
        header += '# scan , fe , type           , timeout, error'+\
                  '                    , errordescription\n'
        with open('./.watchdog/watchdog_blacklist.csv', 'w') as f:
            f.write(header)
            f.close()





def __watchdog_read_blacklist(fe='LFA', returnDict=False):
    """
    Reads blacklist from nominal file and directory to retrieve calibration
    reductions that have already failed in the past for the given frontend.
    Can return a dictionary with all information if param returnDict==True.

    @param fe: frontend
    @type fe: str
    @param returnDict: return dictionary with full blacklist info or not
    @param returnDict: bool
    @return: list (returnDict==False) or dictionary (returnDict==True)
    """
    fe = str.upper(fe)

    # Create Blacklist if non-existent
    __watchdog_check_blacklist()

    # Read blacklist
    with open('./.watchdog/watchdog_blacklist.csv', 'r') as f:
        blacklistdict = {}
        lines = f.readlines()
        for line in lines:
            if line.strip() == '':  # skip empty lines
                continue
            else:
                line_split = line.split(',')
                if line[0] != '#' and str.upper(line_split[1].strip())==fe:
                    calscan = int(line_split[0].strip())
                    calscanfe = line_split[1].strip()
                    calscantype = line_split[2].strip()
                    timeout = line_split[3].strip()
                    error = line_split[4].strip()
                    errordesc = ','.join(line_split[5:]).strip()
                    blacklistdict[calscan] = {'scan':calscan,
                                              'fe':calscanfe,
                                              'type':calscantype,
                                              'timeout':timeout,
                                              'error':error,
                                              'errordescription':errordesc}
    if returnDict:
        return blacklistdict
    else:
        blacklist = [blacklisted for blacklisted in blacklistdict.keys()]
        blacklist.sort()
        return blacklist





def __watchdog_write_to_blacklist(scan, fe, caltype, error, timeout=0):
    """
    Writes scan with all required info into blacklist

    @param scan: scan number to write
    @type scan: int
    @param fe: frontend
    @type fe: str
    @param caltype: type of calibration; Fsweep, WireScan, Pointing, Focus
    @type caltype: str
    @param error: error or exception raised during reduction. Can be a string.
    @type error: Exception/error or str
    @param timeout: if error is TimeoutError, the time out time
    @type timeout: float/int
    """
    fe = str.upper(fe)
    assert fe in ['LFA', 'HFA']

    # Create Blacklist if non-existent
    __watchdog_check_blacklist()

    # Array-specific blacklist
    blacklist = __watchdog_read_blacklist(fe=fe)

    if scan not in blacklist:
        if type(error)==str:
            errorstr = 'Error is only a string, no description available'
        else:
            errorstr = type(error).__name__
            errordesc = error.message
            # If the message is empty, use the string representation of
            # the error
            if errordesc == '':
                errordesc = str(error)
                # For timeout errors, remove single quotes from the string
                if 'timed out' in errordesc:
                    errordesc = errordesc.strip("'")
        caltype2write = caltype.ljust(15)
        timeout = str(int(timeout)).ljust(7)
        errorstr = errorstr.ljust(25)
        with open('./.watchdog/watchdog_blacklist.csv', 'a') as f:
            f.write("  %s, %s, %s, %s, %s, %s\n"%(scan, fe, caltype2write,
                                                  timeout, errorstr,
                                                  errordesc))
            f.close()





# =============================================================================
# donelist functions
# =============================================================================
def __watchdog_check_donelist():
    """Creates hidden watchdog directory and donelist if non-existent"""

    # Create watchdog folder for donelist and others
    if os.path.exists('./.watchdog')==False:
        os.makedirs('./.watchdog')

    # Create csv header
    if not os.path.exists('./.watchdog/watchdog_donelist.csv'):
        header  = '# List of telescope calibration scans that have already\n'
        header += '# been visualized to avoid reducing them again\n'
        # Leave the following spacing untouched! Allows easy reading
        # of donelist
        header += '# scan , fe , type\n'
        with open('./.watchdog/watchdog_donelist.csv', 'w') as f:
            f.write(header)
            f.close()





def __watchdog_read_donelist(fe='LFA', returnDict=False):
    """
    Reads donelist from nominal file and directory to retrieve calibration
    reductions that have already been seen in the past for the given frontend.
    Can return a dictionary with all information if param returnDict==True.

    @param fe: frontend
    @type fe: str
    @param returnDict: return dictionary with full blacklist info or not
    @param returnDict: bool
    @return: list (returnDict==False) or dictionary (returnDict==True)
    """
    fe = str.upper(fe)

    # Create donelist if non-existent
    __watchdog_check_donelist()

    # Read donelist
    with open('./.watchdog/watchdog_donelist.csv', 'r') as f:
        donelistdict = {}
        lines = f.readlines()
        for line in lines:
            if line.strip() == '':  # skip empty lines
                continue
            else:
                line_split = line.split(',')
                if line[0] != '#' and str.upper(line_split[1].strip())==fe:
                    calscan = int(line_split[0].strip())
                    calscanfe = line_split[1].strip()
                    calscantype = line_split[2].strip()
                    donelistdict[calscan] = {'scan':calscan,
                                             'fe':calscanfe,
                                             'type':calscantype}
    if returnDict:
        return donelistdict
    else:
        donelist = [done for done in donelistdict.keys()]
        donelist.sort()
        return donelist





def __watchdog_write_to_donelist(scan, fe, caltype):
    """
    Writes scan with all required info into donelist

    @param scan: scan number to write
    @type scan: int
    @param fe: frontend
    @type fe: str
    @param caltype: type of calibration; Fsweep, WireScan, Pointing, Focus
    @type caltype: str
    """
    fe = str.upper(fe)
    assert fe in ['LFA', 'HFA']

    # Create donelist if non-existent
    __watchdog_check_donelist()

    # Array-specific donelist
    donelist = __watchdog_read_donelist(fe=fe)

    if scan not in donelist:
        with open('./.watchdog/watchdog_donelist.csv', 'a') as f:
            f.write("  %s, %s, %s\n"%(scan, fe, caltype))
            f.close()





# =============================================================================
# KID calibration evaluation functions
# =============================================================================
def __watchdog_evaluate_Fsweep(scan, fe='LFA', warningcolor='yellow'):
    """ Auxiliary function for text generation """
    fD = reduceFsweep(scan, fe=fe, doReturn=True)
    tone_list = fD.keys()

    kids_dict = {}
    kids_withcal = {}
    kids_nocal = {}

    for tone in tone_list:
        if fD[tone]['type']=='KID':
            kids_dict[tone] = fD[tone]
            if type(fD[tone]['phData'])==int:
                kids_nocal[tone] = fD[tone]
            else:
                kids_withcal[tone] = fD[tone]

    nrkids = len(kids_dict.keys())
    nrvalid = len(kids_withcal.keys())

    # initiate message
    message = 'Dictionary contains %i KIDs (%i with phi2dF calibration)\n'%\
              (nrkids, nrvalid)

    # initiate warnings
    messagewarnings = ''

    # next is from ArrayDiag
    febe,av_chains,N_kids = getFebe(fe)
    load=fD[tone_list[0]]['load']
    T_sky = fD[tone_list[0]]['T_sky'] 
    if 'SKY' not in load.upper():
        message += "Info: fsweep on %s\n"%load
    else:
        if T_sky>200:
            message += "Info: T_sky is %i K!\n"%T_sky

    # loop over chains
    noise_corrupted=False
    OK=True
    for chain in av_chains:
        placement=[]
        noise=[]
        depth=[]
        power=[]
        responsivity=[]

        kids=range((chain-1)*N_kids+1,chain*N_kids)
        for kid in kids:
            if kid not in tone_list:
                pass
            else:
                tone=fD[kid]
                placement.append( tone['actual_freq'] - tone['freq'])
                depth.append(tone['depth'])
                responsivity.append(tone['responsivity'])

                #Correct tone power by resonance deep:
                Z_0 =  tone['circleI'] + 1j*tone['circleQ']
                r   =  tone['circleR']
                aux = 30 - 10*np.log10(50)
                KID_power = (20*np.log10(np.abs(Z_0)+r) + aux)
                power.append(KID_power)
                noise.append(tone['KID_amp_noise'] - KID_power)

        if len(power) ==0:
            messagewarnings += "Warning: %s-%i has no valid KIDs\n"%(fe,chain)
            OK=False 
            continue  # skip to next chain

        if len(power)<(N_kids/2):
            messagewarnings += "Warning: %s-%i has only %i KIDs\n"%(fe,chain,
                                                                    len(power))
            OK=False  # DIFFERENT FROM ArrayDiag

        if np.isnan(noise).all():
            noise_corrupted=True  

        else:  
            Noise = np.nanmedian(noise)
            if Noise>-90:
                messagewarnings += "Warning: %s-%i has high noise level, %.1f dBc/Hz\n"%(fe,chain,Noise)
                OK=False

        # calculate per-chain medians
        Placement = np.nanmedian(placement)*1E3
        Depth = np.nanmedian(depth)
        Power = np.nanmedian(power)
        Responsivity = np.nanmedian(responsivity)

        message += "Info: %s-%i has a median responsivity of %.1f rad/MHz\n"%(fe,chain,Responsivity)

        if Power<-60:
            messagewarnings += "Warning: %s-%i has low power signals, %.1f dBm\n"%(fe,chain,Power)
            OK=False 
        elif T_sky<120 and Depth>-2:
            messagewarnings += "Warning: %s-%i has shallow resonances, %.1f dB\n"%(fe,chain,Depth)
            OK=False 
        elif T_sky<160 and Depth>-1.5:
            messagewarnings += "Warning: %s-%i has shallow resonances, %.1f dB\n"%(fe,chain,Depth)
            OK=False 
        elif np.abs(Placement)>81:
            messagewarnings += "Warning: %s-%i: tones are not in resonance, Delta frequency is %i KHz\n"%(fe,chain,Placement)
            OK=False 
        else:
            pass

    if noise_corrupted:
        message += "Info: some chains do not have noise trace analysis.\n"

    # Final
    message = message.strip('\n')
    messagewarnings = messagewarnings.strip('\n')
    status = 'successful' if len(messagewarnings)==0 else 'complete but with warnings'
    resultcolor = 'green' if status=='successful' else warningcolor
    myheader  = 'Reduction of Fsweep %s (%s) %s!'%(scan, fe, status)
    message = myheader + '\n\n' + message

    if len(messagewarnings)>0:
        message += '\n\n' + messagewarnings

    if OK:
        message += "\n\nInfo: Array is 100% operational!"

    return message, resultcolor





def __watchdog_evaluate_WireScan(scan, fe='LFA', warningcolor='yellow'):
    """ Auxiliary function for text generation """
    wD = reduceWireScan(scan, fe=fe, doReturn=True, doPlot=False)
    kid_list = wD.keys()

    nrkids = len(kid_list)
    medianNET = np.nanmedian([wD[kid]['NET'] for kid in kid_list])

    # initiate message
    message = 'Dictionary contains %i KIDs. Median NET: %.1f mK sqrt(s).\n'%\
              (nrkids, medianNET)
    
    # initiate warnings
    messagewarnings = ''

    # next is somewhat analogous to ArrayDiag
    febe,av_chains,N_kids = getFebe(fe)
    T_cabin_C=wD[kid_list[0]]['T_cabin_C']
    T_sky = wD[kid_list[0]]['T_sky'] 
    if T_sky>200:
        message += "Info: T_sky is %i K!\n"%T_sky

    # loop over chains
    OK=True
    for chain in av_chains:
        power = []  # dBm
        ellipticity = []
        net = []  # mK sqrt(s)
        response = [] # kHz/K, how much the resonance moves per Kelvin of extra optical power

        kids=range((chain-1)*N_kids+1,chain*N_kids)
        for kid in kids:
            if kid not in kid_list:
                pass
            else:
                tone = wD[kid]
                power.append(tone['power'])
                ellipticity.append(tone['ellipticity'])
                net.append(tone['NET'])
                response.append(tone['response'])

        if len(power)==0:
            messagewarnings += "Warning: %s-%i has no valid KIDs\n"%(fe,chain)
            OK=False 
            continue

        if len(power)<(N_kids/2):
            messagewarnings += "Warning: %s-%i has only %i KIDs\n"%(fe,chain,
                                                                    len(power))
            OK=False

        # calculate per-chain medians
        Power = np.nanmedian(power)
        Ellipticity = np.nanmedian(ellipticity)
        Net = np.nanmedian(net)
        Response = np.nanmedian(response)

        message += "Info: %s-%i median NET of %.1f mK sqrt(s)\n"%(fe,chain,Net)

        if Power<-60:
            messagewarnings += "Warning: %s-%i has low power signals, %.1f dBm\n"%(fe,chain,Power)
            OK=False
        if Ellipticity>1.5:
            messagewarnings += "Warning: %s-%i has high ellipticity, %.1f\n"%(fe,chain,Ellipticity)
            OK=False
        if Net>5:
            messagewarnings += "Warning: %s-%i has high NET, %.1f mK sqrt(s)\n"%(fe,chain,Net)
            OK=False
        if Response<2.0:
            messagewarnings += "Warning: %s-%i has low responsivity, %.1f kHz/K\n"%(fe,chain,Response)
            OK=False

    # Final
    message = message.strip('\n')
    messagewarnings = messagewarnings.strip('\n')
    status = 'successful' if len(messagewarnings)==0 else 'complete but with warnings'
    resultcolor = 'green' if status=='successful' else warningcolor
    myheader = 'Reduction of WireScan %s (%s) %s!'%(scan, fe, status)
    message = myheader + '\n\n' + message

    if len(messagewarnings)>0:
        message += '\n\n' + messagewarnings

    if OK:
        message += "\n\nInfo: Array is responding well to wire!"
    
    return message, resultcolor





def __watchdog_evaluate_Pointing(scan, fe='LFA', dict={}, warningcolor='yellow'):
    """ Auxiliary function for text generation """
    # CALCULATIONS HERE
    source = dict['source']
    daz, delev, tau,\
    good, medium, bad = dict['daz'], dict['delev'], dict['tau'],\
                        dict['good'], dict['medium'], dict['bad']
    absoffset = (daz**2 + delev**2)**0.5

    # initiate message
    message  = ""
    #message += "############################################\n"
    message += "Phase setting\n"
    message += "Good: %5.1f%% - Medium: %5.1f%% - Bad: %5.1f%%\n"%(good, medium, bad)
    message += "\n"
    message += "apecs> pcorr %4.1f, %4.1f \n"%(daz, delev)
   # message += "############################################\n"
    
    # initiate warnings
    messagewarnings = ''

    # Pointing checks
    if bad > 10.:
        messagewarnings += "Warning: bad phases (%.1f%%) are more than 10%%!\n"%bad
    if absoffset > 15.:
        messagewarnings += "Warning: absolute offset (%.1f arcsec) is more than 15 arcsec!\n"%absoffset

    # Final
    message = message.strip('\n')
    messagewarnings = messagewarnings.strip('\n')
    status = 'successful' if len(messagewarnings)==0 else 'complete but with warnings'
    resultcolor = 'green' if status=='successful' else warningcolor
    myheader = 'Reduction of Pointing %s (%s) on %s %s!'%(scan, fe, source, status)
    message = myheader + '\n\n' + message

    if len(messagewarnings)>0:
        message += '\n\n' + messagewarnings
    
    return message, resultcolor





def __watchdog_evaluate_Calibrator(scan, fe='LFA', dict={}, warningcolor='yellow'):
    """ Auxiliary function for text generation """
    # CALCULATIONS HERE
    source = dict['source']
    daz, delev, tau,\
    good, medium, bad,\
    obsflux, expflux, coup,\
    sensJy, sensK = dict['daz'], dict['delev'], dict['tau'],\
                    dict['good'], dict['medium'], dict['bad'],\
                    dict['obsflux'], dict['expflux'], dict['coup'],\
                    dict['sensJy'], dict['sensK']
    absoffset = (daz**2 + delev**2)**0.5
    percentage = 100.*obsflux/expflux

    # initiate message
    message  = ""
    #message += "############################################\n"
    message += "Phase setting\n"
    message += "Good: %5.1f%% - Medium: %5.1f%% - Bad: %5.1f%%\n"%(good, medium, bad)
    message += "\n"
    message += "Calibration info on %s\n"%source
    message += "FLUX:          %6.2f Jy [expected: %6.2f Jy]\n"%(obsflux, expflux)
    message += "FLUX EFF:      %6.2f %%\n"%percentage
    message += "COUPLING:      %6.2f Jy/K\n"%coup
    message += "SENSITIVITY:   %6.2f mJy sqrt(s)\n"%sensJy
    message += "T-SENS:        %6.2f mK sqrt(s)\n"%sensK
    message += "\n"
    message += "apecs> pcorr %4.1f, %4.1f \n"%(daz, delev)
    #message += "############################################\n"
    
    # initiate warnings
    messagewarnings = ''

    # Pointing checks
    if bad > 10.:
        messagewarnings += "Warning: bad phases (%.1f%%) are more than 10%%!\n"%bad
    if absoffset > 15.:
        messagewarnings += "Warning: absolute offset (%.1f arcsec) is more than 15 arcsec!\n"%absoffset

    # Calibration checks
    if percentage<75. or percentage>125.:
        messagewarnings += "Warning: recovered flux (%.2f%%) is off by more than 25%%!\n"%percentage


    # Final
    message = message.strip('\n')
    messagewarnings = messagewarnings.strip('\n')
    status = 'successful' if len(messagewarnings)==0 else 'complete but with warnings'
    resultcolor = 'green' if status=='successful' else warningcolor
    myheader = 'Reduction of Pointing %s (%s) on %s %s!'%(scan, fe, source, status)
    message = myheader + '\n\n' + message

    if len(messagewarnings)>0:
        message += '\n\n' + messagewarnings
    
    return message, resultcolor





def __watchdog_evaluate_Focus(scan, fe='LFA', dict={}, warningcolor='yellow'):
    """ Auxiliary function for text generation """
    # CALCULATIONS HERE
    direction = dict['direction']
    source = dict['source']
    fval = np.array([dict['flux'][0], dict['FWHM'][0], dict['elli'][0]])
    ferr = np.array([dict['flux'][1], dict['FWHM'][1], dict['elli'][1]])
    options = ['peak flux, white curve', 'FWHM, green curve', 'Ellipticity, red curve']
    ind = np.where(ferr > 0.0)[0]

    # initiate message
    message = ""
    message += "Focus-%s on %s\n\n"%(direction, source)

    # initiate warnings
    messagewarnings = ''

    if len(ind) > 0:
        meanResult = 0.0
        sumw = 0.0
        for i in range(len(fval)):
            if i in ind:
                # worked
                w = 1/ferr[i]**2
                meanResult += fval[i]*w
                sumw += w
                message += "Offset: %5.2f +/- %5.2f (based on %s)\n"%(fval[i], ferr[i], options[i])
            else:
                # failed
                messagewarnings += "Warning: no focus offset found based on %s\n"%options[i]
                message += "Warning: no focus offset found based on %s\n"%options[i]
        meanResult = meanResult/sumw
        message += "\n"
        message += "apecs> fcorr %6.2f, '%1s' \n"%(meanResult, direction)
    else:
        messagewarnings += "Warning: No focus offset was determined!\n"
        message += "Warning: No focus offset was determined!\n"

    # Final
    message = message.strip('\n')
    messagewarnings = messagewarnings.strip('\n')
    status = 'successful' if len(messagewarnings)==0 else 'complete but with warnings'
    resultcolor = 'green' if status=='successful' else warningcolor
    myheader = 'Reduction of Focus %s (%s) %s!'%(scan, fe, status)
    message = myheader + '\n\n' + message

    # keep warnings in the place raised
    #if len(messagewarnings)>0:
    #    message += '\n\n' + messagewarnings
    
    return message, resultcolor





def __watchdog_evaluate_kidcalibration(scan, fe='LFA'):
    """ Generates text for figure update """
    fe = str.upper(fe)
    assert fe in ['LFA', 'HFA'], 'fe must be LFA or HFA'

    # if it is Fsweep or WireScan
    Fsweep_exists = os.path.exists('CalFiles/fsweep_%s_%s.csv'%(scan, fe))
    Wscan_exists = os.path.exists('CalFiles/beam_scanner_%s_%s.csv'%(scan, fe))

    # determine if it is Fsweep or Wirescanner
    iskidcal = True if (Fsweep_exists or Wscan_exists) else False

    # Fsweep
    if iskidcal and Fsweep_exists:
        text, color = __watchdog_evaluate_Fsweep(scan, fe=fe)
        return text, color

    # WireScan
    if iskidcal and Wscan_exists:
        text, color = __watchdog_evaluate_WireScan(scan, fe=fe)
        return text, color





def __watchdog_evaluate_telcalibration(scan, fe='LFA', isPointing=False, hasflux=False, dict={}):
    """ Generates text for figure update """
    fe = str.upper(fe)
    assert fe in ['LFA', 'HFA'], 'fe must be LFA or HFA'

    # Pointing
    if isPointing==True and hasflux==False:
        text, color = __watchdog_evaluate_Pointing(scan, fe=fe, dict=dict)
        return text, color

    # Calibrator
    if isPointing==True and hasflux==True:
        text, color = __watchdog_evaluate_Calibrator(scan, fe=fe, dict=dict)
        return text, color

    # Focus
    if isPointing==False:
        text, color = __watchdog_evaluate_Focus(scan, fe=fe, dict=dict)
        return text, color





# =============================================================================
# External file reading functions
# =============================================================================
def __watchdog_read_scitargets(returnDict=False):
    """ Retrieves science targets from project catalog """

    # Check observation path exists
    assert os.path.exists('../Observation')==True, "Directory '../Observation' does not exist!"
        
    # get catalog file
    obsdirfiles = os.listdir('../Observation')
    catfile = ''
    for file in obsdirfiles:
        if file[-4:]=='.cat':
            catfile = file

    # Check cat file exists
    assert catfile!='', 'Project catalog file not found!'

    # Read catalog
    with open('../Observation/'+catfile, 'r') as f:
        targetdict = {}
        lines = f.readlines()
        for line in lines:
            splitted = line.split(' ')
            target = splitted[0]
            system = splitted[1]
            epoch = splitted[2]
            ra = splitted[3]
            dec = splitted[4]
            velosys = splitted[5]
            velo = splitted[6]

            targetdict[target] = {'system':system,
                                   'epoch':epoch,
                                   'ra':ra,
                                   'dec':dec,
                                   'velosys':velosys,
                                   'velo':velo}

    if returnDict:
        return targetdict

    else:
        targetlist = [target for target in targetdict.keys()]
        targetlist.sort()
        return targetlist





def __watchdog_checkflux(source, fe='LFA'):
    """ 
    Checks if a source has a tabulated flux for the selected frontend, same
    criteria as redcal. Can be used as a pre-check to use redcal if result
    is True or redpnt if result is False.

    @param source: source to check
    @type source: str
    @param fe: frontend to use
    @type fe: str
    @return: bool, True if it has tabulated flux, False otherwise
    """

    # default does not have flux
    result = False

    # if planet, has flux
    if source in ['Uranus','Neptune','Mars','Saturn','Jupiter','Venus']:
        result = True

    # if in calibrator tables, has flux
    else:
        if str.upper(fe) == 'LFA':
            if calibFluxes.has_key(str.upper(source)):
                result = True
        if str.upper(fe) == 'HFA':
            if calibFluxes350.has_key(str.upper(source)):
                result = True

    return result





def __watchdog_findCalScans(fe='LFA', verbose=False):
    """ 
    Reads Obslogs and finds all calibration scans for chosen frontend

    @param fe: frontend, LFA or HFA
    @type fe: str
    @param verbose: print scan selection list or not (default False)
    @type verbose: bool
    @return: 6-tuple: list of Fsweeps, WireScans, Pointings, Pointing-dictionary, Focus, Focus-dictionary
    """
    fe = str.upper(fe)
    assert fe=='LFA' or fe=='HFA', 'fe must be LFA or HFA'

    # Create Blacklist if non-existent
    __watchdog_check_blacklist()

    # Read science target scans
    scitargets = __watchdog_read_scitargets()

    # Read blacklist
    blacklist = __watchdog_read_blacklist(fe=fe)

    # Read already done list
    donelist = __watchdog_read_donelist(fe=fe)

    # no HFA-only mode, so:
    FeBedict = {'LFA': 'AMKID870-AMKID870BE', 'HFA':'AMKID350-AMKID350BE'}
    febe = FeBedict[fe]

    scanlist = []
    calscanlist = []
    fsweep_list = []
    wscan_list = []
    pointing_list = []
    pointing_dict = {}
    focus_list = []
    focus_dict = {}

    messages = []
    files = os.listdir('../obslogs')
    c=0
    for file in files:
        fullfilename = '../obslogs/' + file
        f = open(fullfilename,'r')
        lines = f.readlines()
        index = 0
        start = False
        keys = []
        for index in range(len(lines)):
            line = lines[index]
            if line[0:4]=='<th>':
                keys.append(line[4:-6])
                index+=1
            elif line[0:4]=='<tr>':
                start=True
                index+=1    
            elif line[0:5]=='</tr>':
                index+=1
            else:
                index+=1
            if start:
                message=''
                scan=0 
                for key in keys:
                    line=lines[index]
                    index+=1 
                    if key == 'Scan':                               # 0
                        scan_int = int(line[4:-6])
                        scan = (line[4:-6].ljust(6) + ' | ')

                    if key == 'Source':                             # 1 
                        src = (line[4:-6].ljust(20) + ' | ')
                        source = line[4:-6]

                    if key == 'Scan type':                          # 2
                        scantype = (line[4:-6].ljust(12) + ' | ')

                    if key == 'Observ. mode':                       # 3
                        mode = (line[4:-6].ljust(12) + ' | ')

                    if key == 'Frontend-backend':                   # 4
                        thisFeBe = line[4:-6]
                        if FeBedict['HFA'] in thisFeBe:
                            thisfe = ('LFA + HFA'.ljust(12) + ' | ')
                        elif FeBedict['LFA'] in thisFeBe:
                            thisfe = ('LFA'.ljust(12) + ' | ')
                        else:
                            thisfe = ('NOT AMKID!'.ljust(12) + ' | ')

                    if key == 'Command':
                        command = (line[4:-6].ljust(12) + ' | ')
                        # only add first 12 characters
                        command = command[:12] + ' | '              # 5

                    if key == 'Scan duration':
                        duration = (line[4:-6].ljust(8) + ' | ')    # 6

                    if key == 'Scan status':
                        status = (line[4:-6].ljust(12) + ' | ')     # 7

                    if key == 'Comment':                            # last
                        comment = (line[4:-6])[0:85]       
                        message += scan + src + scantype + mode + thisfe +\
                                   command + duration + status

                start = False

                # Additional condition to avoid reducing kid searches
                isKidSearch = False
                try:
                    isKidSearch = scanIsKidSearch(scan_int, fe=fe)
                except:
                    isKidSearch = False

                # If it is a KID calibration
                if (('calibrate(' in command) or ('beamscan(' in command))\
                    and 'go(' not in command\
                    and 'load(' not in command\
                    and fe in thisfe\
                    and 'OK' in status:

                    # Additional condition to avoid reducing kid searches
                    isKidSearch = False
                    try:
                        isKidSearch = scanIsKidSearch(scan_int, fe=fe)
                    except:
                        isKidSearch = False

                    # if it is kid search, ignore and mention
                    if '-999' not in duration and scan_int not in blacklist\
                        and isKidSearch==True:
                        message += 'is KID search'.ljust(15) + ' | '
                        message += comment

                    # and is finished and not in blacklist, consider it
                    elif '-999' not in duration and scan_int not in blacklist\
                         and isKidSearch==False:
                        message += 'SCAN CONSIDERED'.ljust(15) + ' | '
                        message += comment
                        calscanlist.append(scan_int)
                        if 'calibrate(' in command:
                            fsweep_list.append(scan_int)
                        if 'beamscan(' in command:
                            wscan_list.append(scan_int)

                    # if is finished but blacklisted, mention
                    elif '-999' not in duration and scan_int in blacklist:
                        message += 'IN BLACKLIST'.ljust(15) + ' | '
                        message += comment

                    # if ongoing, don't add
                    else:
                        message += 'SCAN ONGOING'.ljust(15) + ' | '
                        message += comment

                # If it is a TELESCOPE/FLUX calibration done in a non-science target
                elif (('point(' in command) or ('focus(' in command))\
                    and source not in scitargets\
                    and 'go(' not in command\
                    and 'load(' not in command\
                    and fe in thisfe\
                    and 'OK' in status:

                    # and is finished and not in blacklist and not already reduced,
                    # then consider it
                    if '-999' not in duration and scan_int not in blacklist\
                        and scan_int not in donelist:
                        message += 'SCAN CONSIDERED'.ljust(15) + ' | '
                        message += comment
                        calscanlist.append(scan_int)
                        if 'point(' in command:
                            pointing_list.append(scan_int)
                            hasflux = __watchdog_checkflux(source=source, fe=fe)
                            pointing_dict[scan_int] = {'source':source,
                                                       'hasflux':hasflux}
                        if 'focus(' in command:
                            focus_list.append(scan_int)
                            focus_dict[scan_int] = {'source':source,
                                                    'direction':scantype.split()[0][-1]}

                    # if is finished but blacklisted, mention
                    elif '-999' not in duration and scan_int in blacklist:
                        message += 'IN BLACKLIST'.ljust(15) + ' | '
                        message += comment

                    # if is finished and already done, mention
                    elif '-999' not in duration and scan_int in donelist:
                        message += 'ALREADY DONE'.ljust(15) + ' | '
                        message += comment

                    # if ongoing, don't add
                    else:
                        message += 'SCAN ONGOING'.ljust(15) + ' | '
                        message += comment

                # not a calibration of any type
                else:
                    message += 'SCAN DISCARDED'.ljust(15) + ' | '
                    message += comment

                if len(keys) != 0:
                    keys_toshow = keys
                    c+=1
                scanlist.append(scan_int)
                messages.append(message)

    scanarr = np.array(scanlist)
    order = scanarr.argsort()
    messages_sorted = [messages[i] for i in order]
    if verbose:
        for message in messages_sorted:
            print(message)
        print('============')
        print('OBSLOG KEYS:')
        print('============')
        print(keys_toshow)

    calscanlist.sort()
    fsweep_list.sort()
    wscan_list.sort()
    pointing_list.sort()
    focus_list.sort()
    return fsweep_list, wscan_list, pointing_list, pointing_dict, focus_list, focus_dict
    




# =============================================================================
# List/Dictionary-reducing functions
# =============================================================================
def __watchdog_reduce_Fsweep_list(fsweep_list, fe='LFA', timeout=60, overwrite=False, doPlot=True, fig=None):
    import signal as temp
    fe = str.upper(fe)

    # info print
    info('Processing Fsweeps (%s)'%fe)

    # track reductions
    total = len(fsweep_list)
    already_reduced = 0

    # Iterate over fsweep list
    for fsweep in fsweep_list:
        temp.signal(temp.SIGALRM, __watchdog_timeout_handler)
        try:
            # start alarm for timeout
            temp.alarm(timeout)

            # check reduction exists
            reductionexists = os.path.exists('CalFiles/fsweep_%s_%s.csv'%(fsweep, fe))
            starttext  = 'Now processing Fsweep %s (%s):'%(fsweep, fe)
            starttext += '\n\nTimeout in %i seconds, be patient...'%timeout

            # does not exist
            if reductionexists==False:
                # close PGP if opened by Pointing/Focus
                __watchdog_closePGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # check if it is an Fsweep and reduce
                if scanIsFsweep(fsweep, fe=fe)==False:
                    raise NotKIDCalError('scan does not exist or is not an Fsweep')
                reduceFsweep(fsweep, fe=fe)

                # stop alarm if worked
                temp.alarm(0)

                # evaluate calibration
                resulttext, resultcolor  = __watchdog_evaluate_kidcalibration(fsweep, fe=fe)

                # print result text
                __watchdog_announce(resulttext)

                # display result text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)

                # scan blankspace
                print('\n\n\n')

            # exists but overwrite
            elif reductionexists==True and overwrite==True:
                # close PGP if opened by Pointing/Focus
                __watchdog_closePGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # check if it is an Fsweep and reduce
                if scanIsFsweep(fsweep, fe=fe)==False:
                    raise NotKIDCalError('scan does not exist or is not an Fsweep')
                reduceFsweep(fsweep, fe=fe, overwrite=True)

                # stop alarm if worked
                temp.alarm(0)

                # evaluate calibration
                resulttext, resultcolor  = __watchdog_evaluate_kidcalibration(fsweep, fe=fe)

                # print result text
                __watchdog_announce(resulttext)

                # display result text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)

                # scan blankspace
                print('\n\n\n')

            # exists and not overwrite
            else:
                already_reduced += 1

        # if failed, write to blacklist unless CTRL+C
        except KeyboardInterrupt:
            temp.alarm(0)
            raise KeyboardInterrupt
        
        except TimeoutError as e:
            temp.alarm(0)
            errorstr  = 'Reduction of Fsweep %i (%s) failed!'%(fsweep, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\nAt a timeout of %i s'%timeout
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(fsweep, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(fsweep,fe,'Fsweep',e,timeout)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')
        
        except Exception as e:
            temp.alarm(0)

            # if it is a plotting error, just pass
            if type(e).__name__ == 'TclError':
                pass

            else:
                errorstr  = 'Reduction of Fsweep %i (%s) failed!'%(fsweep, fe)
                exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
                errorstr += '\n\nException was: \n%s'%exceptstr
                errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(fsweep, fe)
                __watchdog_announce(errorstr)
                __watchdog_write_to_blacklist(fsweep,fe,'Fsweep',e,0)
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
                # scan blankspace
                print('\n\n\n')
        
        finally:
            # stop alarm in case it was not stopped
            temp.alarm(0)

    if already_reduced==total:
        info('No new Fsweeps to reduce.')





def __watchdog_reduce_WireScan_list(wscan_list, fe='LFA', timeout=60, overwrite=False, doPlot=True, fig=None):
    import signal as temp
    fe = str.upper(fe)

    # info print
    info('Processing WireScans (%s)'%fe)

    # track reductions
    total = len(wscan_list)
    already_reduced = 0

    # Iterate over wscan list
    for wscan in wscan_list:
        temp.signal(temp.SIGALRM, __watchdog_timeout_handler)
        try:
            # start alarm for timeout
            temp.alarm(timeout)

            # check reduction exists
            reductionexists = os.path.exists('CalFiles/beam_scanner_%s_%s.csv'%(wscan, fe))
            starttext  = 'Now processing WireScan %s (%s):'%(wscan, fe)
            starttext += '\n\nTimeout in %i seconds, be patient...'%timeout

            # does not exist
            if reductionexists==False:
                # close PGP if opened by Pointing/Focus
                __watchdog_closePGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # check if it is a WireScan and reduce
                if scanIsBeamscan(wscan, fe=fe)==False:
                    raise NotKIDCalError('scan does not exist or is not a WireScan')
                reduceWireScan(wscan, fe=fe, doPlot=False, fig=fig)

                # stop alarm if worked
                temp.alarm(0)

                # evaluate calibration
                resulttext, resultcolor = __watchdog_evaluate_kidcalibration(wscan, fe=fe)

                # print result text
                __watchdog_announce(resulttext)

                # display result text and wirescan plot in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)
                    __watchdog_figure_ensure()
                    reduceWireScan(wscan, fe=fe, doPlot=doPlot, fig=fig)
                    __watchdog_figure_update(fig=fig, pausetime=10)

                # scan blankspace
                print('\n\n\n')

            # exists but overwrite
            if reductionexists==True and overwrite==True:
                # close PGP if opened by Pointing/Focus
                __watchdog_closePGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # check if it is a WireScan and reduce
                if scanIsBeamscan(wscan, fe=fe)==False:
                    raise NotKIDCalError('scan does not exist or is not a WireScan')
                reduceWireScan(wscan, fe=fe, overwrite=True, doPlot=False, fig=fig)

                # stop alarm if worked
                temp.alarm(0)

                # evaluate calibration
                resulttext, resultcolor = __watchdog_evaluate_kidcalibration(wscan, fe=fe)

                # print result text
                __watchdog_announce(resulttext)

                # display result text and wirescan plot in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)
                    __watchdog_figure_ensure()
                    reduceWireScan(wscan, fe=fe, doPlot=doPlot, fig=fig)
                    __watchdog_figure_update(fig=fig, pausetime=10)

                # scan blankspace
                print('\n\n\n')

            # exists and not overwrite
            else:
                already_reduced += 1

        # if failed, write to blacklist unless CTRL+C
        except KeyboardInterrupt:
            temp.alarm(0)
            raise KeyboardInterrupt

        except TimeoutError as e:
            temp.alarm(0)
            errorstr  = 'Reduction of WireScan %i (%s) failed!'%(wscan, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\nAt a timeout of %i s'%timeout
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(wscan, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(wscan,fe,'WireScan',e,timeout)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')

        except Exception as e:
            temp.alarm(0)

            # if it is a plotting error, just pass
            if type(e).__name__ == 'TclError':
                pass

            else:
                errorstr  = 'Reduction of WireScan %i (%s) failed!'%(wscan, fe)
                exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
                errorstr += '\n\nException was: \n%s'%exceptstr
                errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(wscan, fe)
                __watchdog_announce(errorstr)
                __watchdog_write_to_blacklist(wscan,fe,'WireScan',e,0)
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
                # scan blankspace
                print('\n\n\n')

        finally:
            temp.alarm(0)

    if already_reduced==total:
        info('No new WireScans to reduce.')





def __watchdog_reduce_Pointing_list(pointing_list, pointing_dict, fe='LFA', timeout=60, doPlot=True, fig=None, skipall=False, writecals=True):
    import signal as temp
    fe = str.upper(fe)

    # info print
    info('Processing Pointings (%s)'%fe)

    # track reductions
    total = len(pointing_list)
    already_reduced = 0

    # Iterate over pointing list
    for pointing in pointing_list:
        temp.signal(temp.SIGALRM, __watchdog_timeout_handler)

        # Determine if it has tabulated flux
        hasflux = pointing_dict[pointing]['hasflux']
        hasfluxtext = '\n\nHas tabulated flux: using redcal()' if hasflux else \
                      '\n\nLacks tabulated flux: using redpnt()'
        starttext  = 'Now processing Pointing %s (%s) on %s:'%(pointing, fe, pointing_dict[pointing]['source'])
        starttext += hasfluxtext
        starttext += '\n\nTimeout in %i seconds, be patient...'%timeout
        
        try:
            # start alarm for timeout
            temp.alarm(timeout)

            # Working skipall
            if skipall:
                __watchdog_write_to_donelist(pointing, fe=fe, caltype='Pointing')

            # Normal reduction
            else:
                # Open PGP if closed by Fsweep/WireScan
                __watchdog_openPGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # reduce pointing with redcal or redpnt depending on flux availability
                mydict = {}
                if hasflux==False:
                    daz, delev, tau,\
                    good, medium, bad = redpnt(pointing, fe=fe, doPrint=False, doReturn=True)
                    mydict = {'source':pointing_dict[pointing]['source'],
                              'daz':daz,
                              'delev':delev,
                              'tau':tau,
                              'good':good,
                              'medium':medium,
                              'bad':bad}
                else:
                    if writecals==True:
                        if os.path.exists('./CalFiles/')==False:
                            os.makedirs('./CalFiles/')
                        outtxt = './CalFiles/fluxcal_%s.txt'%str.upper(fe)
                    else:
                        outtxt = None
                    daz, delev, tau,\
                    good, medium, bad,\
                    obsflux, expflux, coup,\
                    sensJy, sensK = redcal(pointing, fe=fe, doPrint=False, doReturn=True, outtxt=outtxt)
                    mydict = {'source':pointing_dict[pointing]['source'],
                              'daz':daz,
                              'delev':delev,
                              'tau':tau,
                              'good':good,
                              'medium':medium,
                              'bad':bad,
                              'obsflux':obsflux,
                              'expflux':expflux,
                              'coup':coup,
                              'sensJy':sensJy,
                              'sensK':sensK}

                # stop alarm if worked
                temp.alarm(0)

                # Crash reduct if failed
                if good == -1:
                    raise ValueError("Failed computing good, medium and bad phases. Try getPhi(%i, fe='%s') and debug..."%(pointing, fe))

                # evaluate calibration
                resulttext, resultcolor = __watchdog_evaluate_telcalibration(pointing, fe=fe,
                                                                             isPointing=True, hasflux=hasflux,
                                                                             dict=mydict)

                # print result text
                __watchdog_announce(resulttext)

                # write to donelist
                point_type = 'Pointing' if hasflux == False else 'Calibrator'
                __watchdog_write_to_donelist(pointing, fe=fe, caltype=point_type)

                # display result text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)

                # scan blankspace
                print('\n\n\n')

        # if failed, write to blacklist unless CTRL+C
        except KeyboardInterrupt:
            temp.alarm(0)
            raise KeyboardInterrupt

        except TimeoutError as e:
            temp.alarm(0)
            errorstr  = 'Reduction of Pointing %i (%s) failed!'%(pointing, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\nAt a timeout of %i s'%timeout
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(pointing, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(pointing,fe,'Pointing',e,timeout)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')

        except Exception as e:
            temp.alarm(0)
            errorstr  = 'Reduction of Pointing %i (%s) failed!'%(pointing, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(pointing, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(pointing,fe,'Pointing',e,0)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')

        finally:
            # stop alarm in case it was not stopped
            temp.alarm(0)

    if already_reduced==total:
        info('No new Pointings to reduce.')





def __watchdog_reduce_Focus_list(focus_list, focus_dict, fe='LFA', timeout=60, doPlot=True, fig=None, skipall=False):
    import signal as temp
    fe = str.upper(fe)

    # info print
    info('Processing Foci (%s)'%fe)

    # track reductions
    total = len(focus_list)
    already_reduced = 0

    # Iterate over focus list
    for focus in focus_list:
        temp.signal(temp.SIGALRM, __watchdog_timeout_handler)

        # Determine focus direction
        direction = focus_dict[focus]['direction']
        directiontext = '\n\nFocus direction: %s'%direction
        starttext  = 'Now processing Focus %s (%s) on %s:'%(focus, fe, focus_dict[focus]['source'])
        starttext += directiontext
        starttext += '\n\nTimeout in %i seconds, be patient...'%timeout
        
        try:
            # start alarm for timeout
            temp.alarm(timeout)

            # Working skipall
            if skipall:
                __watchdog_write_to_donelist(focus, fe=fe, caltype='Focus-%s'%direction)

            # Normal reduction
            else:
                # Open PGP if closed by Fsweep/WireScan
                __watchdog_openPGP()

                # print start text
                __watchdog_announce(starttext)

                # display start text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=starttext+__watchdog_returnlogo(skip='above'),
                                            centertext=False, fontsize=12, flashcolor='cyan')

                # reduce focus with redmfoc
                fval, ferr = redmfoc(focus, fe=fe, doReturn=True, infoinplot=True)

                mydict = {'source':focus_dict[focus]['source'],
                          'direction':direction,
                          'flux':(fval[0], ferr[0]),
                          'FWHM':(fval[1], ferr[1]),
                          'elli':(fval[2], ferr[2])}

                # stop alarm if worked
                temp.alarm(0)

                # evaluate calibration
                resulttext, resultcolor = __watchdog_evaluate_telcalibration(focus, fe=fe, isPointing=False,
                                                                             dict=mydict)

                # print result text
                __watchdog_announce(resulttext)

                # write to donelist
                __watchdog_write_to_donelist(focus, fe=fe, caltype='Focus-%s'%direction)

                # display result text in figure if requested
                if doPlot and fig is not None:
                    __watchdog_figure_ensure()
                    __watchdog_figure_flash(fig=fig, text=resulttext, flashcolor=resultcolor)
                    __watchdog_figure_text(fig=fig, text=resulttext, facecolor=resultcolor)

                # scan blankspace
                print('\n\n\n')

        # if failed, write to blacklist unless CTRL+C
        except KeyboardInterrupt:
            temp.alarm(0)
            raise KeyboardInterrupt

        except TimeoutError as e:
            temp.alarm(0)
            errorstr  = 'Reduction of Focus %i (%s) failed!'%(focus, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\nAt a timeout of %i s'%timeout
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(focus, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(focus,fe,'Focus-%s'%direction,e,timeout)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')

        except Exception as e:
            temp.alarm(0)
            errorstr  = 'Reduction of Focus %i (%s) failed!'%(focus, fe)
            exceptstr = type(e).__name__ + ': ' + (str(e)[:60] + ' ...' if len(str(e))>60 else str(e))
            errorstr += '\n\nException was: \n%s'%exceptstr
            errorstr += '\n\nWriting scan %i (%s) to blacklist...'%(focus, fe)
            __watchdog_announce(errorstr)
            __watchdog_write_to_blacklist(focus,fe,'Focus-%s'%direction,e,0)
            if doPlot and fig is not None:
                __watchdog_figure_ensure()
                __watchdog_figure_flash(fig=fig, text=errorstr, flashcolor='red')
            # scan blankspace
            print('\n\n\n')

        finally:
            # stop alarm in case it was not stopped
            temp.alarm(0)

    if already_reduced==total:
        info('No new Foci to reduce.')





# =============================================================================
# Function that actually runs watchdog
# =============================================================================
def watchdog(mode='LFA', loop=True, doTelCals=True, timeout='default', doPlot=True, doAll=False, skipall=False, firstloop=True):
    """
    Run the Watchdog calibration reduction function. Reduces all new Fsweeps,
    WireScans, Pointings, and Foci for the specified mode (LFA or DUAL).
    In DUAL mode, it only reduces Pointings and Foci for HFA, since it requires
    more optical precision.
    Can run in loop mode to continuously check for new calibrations.

    @param mode: 'LFA' or 'DUAL', which frontend(s) to reduce
    @type mode: str
    @param loop: whether to run in loop mode (True) or single-run mode (False)
    @type loop: bool
    @param doTelCals: reduce Telescope calibrations (Pointings and Foci, default True)
    @type doTelCals: bool
    @param timeout: timeout in seconds for each calibration reduction (default 60s)
    @type timeout: int, float, or 'default'
    @param doPlot: whether to plot the results (default True)
    @type doPlot: bool
    @param doAll: reduces also LFA pointing+focus in DUAL mode (default False)
    @type doAll: bool
    @param skipall: whether to skip all Telescope calibrations (default False).
                    Useful to use one time with loop=False to skip all
                    previous Telescope calibrations (mark as done) and then run
                    Watchdog in loop mode for the session.
    @type skipall: bool
    @param firstloop: whether this is the first loop (default True). Used to
                      check if the current directory is a Reduction folder.
    """
    global __watchdog_MPL_figure
    assert type(mode) == str, "mode must be a string"
    mode = str.upper(mode)
    assert mode in ['LFA', 'DUAL'], "mode must be 'LFA' or 'DUAL'"
    mode_toprint = 'LFA' if mode=='LFA' else 'LFA + HFA'
    assert loop in [True, False], 'loop must be True or False'
    assert type(timeout) in [int, float] or timeout == 'default', 'timeout must be an integer, float, or "default"'
    timeout = int(timeout) if timeout!='default' else timeout
    if timeout!='default':
        assert timeout < 600, 'Timeout is larger than 10 minutes!'

    # Check current directory is a "Reduction" directory, otherwise ask if continue
    if firstloop==True:
        cwd = os.getcwd()
        if str.upper(cwd.split('/')[-1])!='REDUCTION':
            message  = '-----------------------------------------------------\n'
            message += '-----------            Warning!           -----------\n'
            message += '-----------------------------------------------------\n'
            message += 'Current directory:\n'
            message += '%s\n'%cwd
            message += 'is not a Reduction folder. You may miss the required\n'
            message += 'logging folder for Watchdog. It is recommended to run\n'
            message += 'Watchdog in the Reduction folder of the project.\n\n'
            message += 'Likely only Fsweep and WireScan reductions will work.\n'
            message += '\nContinue anyways? (y/N)'

            user_input = raw_input(message)
            user_input = str(user_input)

            if str.upper(user_input) in ['', 'N', 'NO']:
                info('Quitting Watchdog')
                return

        # for next loops, don't check current directory
        firstloop=False

    # check blacklist
    __watchdog_check_blacklist()

    # check donelist
    __watchdog_check_donelist()

    # LFA timeout computations
    calfactor = 1.5  # more time for Pointing/Focus
    if timeout=='default':
        default_lfatimeout = 90  # seconds for LFA KID calibrations
        lfatimeouts = [default_lfatimeout, int(default_lfatimeout*calfactor)]  # more time for Pointing/Focus
    else:
        lfatimeouts = [timeout, int(timeout*calfactor)]  # more time for Pointing/Focus

    # HFA timeout computations
    hfatimeouts = [int(lfatimeouts[0]*3), int(lfatimeouts[1]*3)]  # 3x time for HFA (3x KIDs in HFA)

    # Initialize figure and assign to global variable
    if doPlot:
        __watchdog_figure_ensure()

    # print logo
    __watchdog_printlogo()

    # Initial info print
    if loop==False:
        info('Watchdog in single-run mode for %s.'%mode_toprint)
    else:
        info('Watchdog in loop mode for %s, CTRL+C to exit!'%mode_toprint)

    # define LFA lists/dicts
    fsL_LFA, wsL_LFA, pL_LFA, pD_LFA, fL_LFA, fD_LFA = __watchdog_findCalScans(fe='LFA')

    # if mode == 'LFA', reduce Fsweeps and WireScans for LFA, and Pointings and Foci for LFA
    if mode == 'LFA':
        __watchdog_reduce_Fsweep_list(fsL_LFA, fe='LFA', timeout=lfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        __watchdog_reduce_WireScan_list(wsL_LFA, fe='LFA', timeout=lfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        if doTelCals==True:
            __watchdog_reduce_Pointing_list(pL_LFA, pD_LFA, fe='LFA', timeout=lfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                   skipall=skipall)
            __watchdog_reduce_Focus_list(fL_LFA, fD_LFA, fe='LFA', timeout=lfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                skipall=skipall)

    # if mode == 'DUAL', reduce Fsweeps and WireScans for both LFA and HFA (but first HFA), but only reduce Pointings and Foci for HFA
    elif mode == 'DUAL':
        # define HFA lists/dicts
        fsL_HFA, wsL_HFA, pL_HFA, pD_HFA, fL_HFA, fD_HFA = __watchdog_findCalScans(fe='HFA')
        __watchdog_reduce_Fsweep_list(fsL_HFA, fe='HFA', timeout=hfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        __watchdog_reduce_WireScan_list(wsL_HFA, fe='HFA', timeout=hfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        __watchdog_reduce_Fsweep_list(fsL_LFA, fe='LFA', timeout=lfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        __watchdog_reduce_WireScan_list(wsL_LFA, fe='LFA', timeout=lfatimeouts[0], doPlot=doPlot, fig=__watchdog_MPL_figure)
        if doTelCals==True:
            __watchdog_reduce_Pointing_list(pL_HFA, pD_HFA, fe='HFA', timeout=hfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                   skipall=skipall)
            __watchdog_reduce_Focus_list(fL_HFA, fD_HFA, fe='HFA', timeout=hfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                skipall=skipall)
            if doAll==True:
                __watchdog_reduce_Pointing_list(pL_LFA, pD_LFA, fe='LFA', timeout=lfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                   skipall=skipall)
                __watchdog_reduce_Focus_list(fL_LFA, fD_LFA, fe='LFA', timeout=lfatimeouts[1], doPlot=doPlot, fig=__watchdog_MPL_figure,
                                   skipall=skipall)


    # single-run: reduce all calibrations in the list once, then exit
    if loop==False:
        info('All calibrations in the list have been reduced once, exiting Watchdog.')
        return

    # loop: reduce all calibrations in the list, then wait 5 seconds and check again
    if loop==True:
        info('Checking back in 5 seconds...')
        time_0 = time.time()
        while True:
            time_current = time.time()
            if time_current - time_0 > 5:  # at least 5 seconds
                print('')
                print('')
                print('')
                watchdog(mode=mode, loop=True, doTelCals=doTelCals, timeout=timeout, doPlot=doPlot, skipall=skipall, firstloop=firstloop)