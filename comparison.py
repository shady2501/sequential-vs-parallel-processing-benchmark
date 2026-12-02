import sequential
import paralell_threading

def main():
    # Execute the processing to calculate elapsed times
    sequential.main()
    paralell_threading.main()
    
    # Retrieve the elapsed times
    elapsed_time_sequential = sequential.elapsed_time_sequential
    elapsed_time_paralell_threading = paralell_threading.elapsed_time_paralell_threading
    
    # Print the elapsed times
    print(f"Sequential processing time: {elapsed_time_sequential:.2f} seconds")
    print(f"Parallel threading processing time: {elapsed_time_paralell_threading:.2f} seconds")
    
    # Calculate and print the difference
    time_difference = elapsed_time_sequential - elapsed_time_paralell_threading
    print(f"Time difference: {time_difference:.2f} seconds")

if __name__ == '__main__':
    main()
