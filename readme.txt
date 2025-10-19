Execution Flow
Privilege Escalation Check: Determines if running with administrator rights

Process Criticality: If admin, marks process as system-critical

Resource Attacks Launch:

Spawns CPU stress processes

Starts memory allocation thread

Auto-intensification: Increases process count after 10 seconds

Monitoring: Real-time display of resource consumption

Cleanup: On kill signal, terminates all processes and clears memory

System Impact
Without Administrator Rights:

High CPU utilization (100% across all cores)

Rapid memory consumption leading to system slowdown

Potential application crashes due to resource starvation

With Administrator Rights:

All of the above plus:

BSOD trigger capability if process terminates

System instability from critical process manipulation

Higher likelihood of complete system failure

Technical Dependencies
ctypes: For Windows Native API access

multiprocessing: For parallel process creation

msvcrt: For keyboard input monitoring (Windows-specific)

threading: For concurrent memory allocation