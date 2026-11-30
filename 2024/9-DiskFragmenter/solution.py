def solution():
    file = open("input.txt", "r")
    line = file.readline().strip()

    disk: list[int] = []

    for i in range(len(line)):
        block_size = int(line[i])
        block_id = -1
        if i % 2 == 0:
            block_id = i // 2
        for _ in range(block_size):
            disk.append(block_id)
        # print(disk, i)

    def part1():
        disk_len = len(disk)
        for idx, block_id in enumerate(disk[::-1]):
            if block_id == -1:
                continue
            curr_pos = disk_len - idx - 1
            next_empty = disk.index(-1)
            if next_empty > curr_pos:
                break
            disk[disk.index(-1)] = block_id
            disk[curr_pos] = -1
            # print(disk)
        
        checksum = 0
        for idx, block_id in enumerate(disk):
            if block_id == -1: continue
            checksum += idx * block_id
        
        print(checksum)
        # Answ1: 6343589078031 -- too low
        # Answ2: 6346871685398 -- correct!

    def part2():
        pass

    part1()
    part2()

if __name__ == '__main__':
    solution()
