import ctypes
import multiprocessing
import os
import sys
import threading
import time
import signal
import sys

stop_signal = False
processes = []
mem_blocks = []

def stress_cpu():
    """CPU stress function that checks for stop signal"""
    while not stop_signal:
        for i in range(100000):
            _ = i * i
    print("CPU stressor stopping...")

def allocate_memory():
    """Memory allocation that checks for stop signal"""
    global mem_blocks
    chunk_size = 50 * 1024 * 1024
    while not stop_signal:
        try:
            mem_blocks.append(' ' * chunk_size)
            time.sleep(0.1) 
        except MemoryError:
            print("Memory allocation reached limit")
            break
    print("Memory allocator stopping...")

def is_admin():
    """Check if the program is running with Administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def set_critical_process():
    """Mark this process as critical to system operation"""
    try:
        ntdll = ctypes.WinDLL('ntdll.dll')
        RtlSetProcessIsCritical = ntdll.RtlSetProcessIsCritical
        RtlSetProcessIsCritical.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_int)
        RtlSetProcessIsCritical(1, 0, 0)
        print("Process marked as CRITICAL - system will crash if terminated!")
        return True
    except Exception as e:
        print(f"Could not set critical process: {e}")
        return False

def cleanup():
    """Stop all stress tests and cleanup"""
    global stop_signal, processes, mem_blocks
    
    print("\n=== KILL SWITCH ACTIVATED ===")
    print("Stopping all stress tests...")
    
    stop_signal = True
    
    for p in processes:
        try:
            p.terminate()
        except:
            pass
    
    time.sleep(2)
    
    for p in processes:
        try:
            p.kill()
        except:
            pass
    
    mem_blocks.clear()
    
    print("Cleanup completed! System should stabilize shortly.")
    print("You may need to press Enter to exit completely.")
    
    try:
        ntdll = ctypes.WinDLL('ntdll.dll')
        RtlSetProcessIsCritical = ntdll.RtlSetProcessIsCritical
        RtlSetProcessIsCritical(0, 0, 0)
    except:
        pass

def signal_handler(sig, frame):
    """Handle Ctrl+P keyboard interrupt"""
    cleanup()
    sys.exit(0)

def setup_kill_switch():
    """Set up the Ctrl+P kill switch"""
    print("=== SAFETY ENABLED ===")
    print("Press CTRL+P at any time to STOP the stress test and cleanup")
    print("Starting stress test in 3 seconds...")
    time.sleep(3)
    
    try:
        def keyboard_listener():
            import msvcrt
            print("Listening for 'P' key press to stop...")
            while not stop_signal:
                if msvcrt.kbhit():
                    key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                    if key == 'p':
                        cleanup()
                        os._exit(0)
        
        keyboard_thread = threading.Thread(target=keyboard_listener, daemon=True)
        keyboard_thread.start()
        
    except ImportError:
        print("Using fallback kill switch (Ctrl+C in terminal)")
        signal.signal(signal.SIGINT, signal_handler)

def main():
    print("=== WINDOWS 10 STRESS TEST WITH KILL SWITCH ===")
    print("EDUCATIONAL USE ONLY - RUN IN VIRTUAL MACHINE")
    print("=" * 55)
    
    setup_kill_switch()
    
    is_critical = False
    
    if is_admin():
        print("Elevated privileges confirmed.")
        is_critical = set_critical_process()
    else:
        print("No admin privileges - limited impact mode.")
    
    print("Launching CPU stress processes...")
    cpu_count = multiprocessing.cpu_count()
    for _ in range(cpu_count * 2): 
        try:
            p = multiprocessing.Process(target=stress_cpu)
            p.start()
            processes.append(p)
        except Exception as e:
            print(f"Failed to start process: {e}")
            break
    
    print("Starting memory allocation...")
    memory_thread = threading.Thread(target=allocate_memory, daemon=True)
    memory_thread.start()
    
    print("\n=== STRESS TEST ACTIVE ===")
    print(f"Running {len(processes)} CPU stressors")
    print(f"Allocated {len(mem_blocks) * 50} MB of memory")
    print("System stability degrading...")
    print("Press 'P' key to STOP everything!")
    
    start_time = time.time()
    try:
        while not stop_signal:
            elapsed = time.time() - start_time
            print(f"Elapsed time: {elapsed:.1f}s | Processes: {len(processes)} | Memory chunks: {len(mem_blocks)}", end='\r')
            time.sleep(1)
            
            if elapsed > 10 and len(processes) < cpu_count * 4:
                try:
                    p = multiprocessing.Process(target=stress_cpu)
                    p.start()
                    processes.append(p)
                except:
                    pass
    
    except KeyboardInterrupt:
        cleanup()

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()