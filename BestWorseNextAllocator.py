class Node:
    def __init__(self, begin, length, move=None):
        self.begin = begin
        self.length = length
        self.move = move
class Manager:
    def __init__(self,TotalSize):#it starts with one big free block that covers everything then remembers where Next Fit stopped last time
        self.top = Node(0, TotalSize)
        self.TotalSize = TotalSize
        self.prevNF = None
    def FreeList(self):
        curr = self.top
        out = []
        while curr:
            out.append(f"[{curr.begin},{curr.length}]")
            curr = curr.move
        print("Free List:", " -> ".join(out) if out else "EMPTY")
    def spltANDaloc(self, prev, curr,size):#it takes memory from the current free block but if the size matches exactly, the block disappears
        # or it would cut the requested size from the front
        alocStart = curr.begin
        exact = curr.length == size
        if exact:
            if prev:
                prev.move = curr.move
            else:
                self.top = curr.move
        else:
            curr.begin += size
            curr.length -= size
        return alocStart, exact
    def alocBestFit(self,size):#scans the whole free list then keeps looking for the smallest block that can still fit the request
        prev, curr = None, self.top
        best, bestPrev = None, None
        minDiff = float("inf")
        while curr:
            if curr.length >= size:
                diff = curr.length - size
                if diff < minDiff:
                    minDiff = diff
                    best, bestPrev = curr, prev#stops early if it finds a perfect match
                    if diff == 0:
                        break
            prev, curr = curr, curr.move
        if not best:
            return None
        addr, _ = self.spltANDaloc(bestPrev, best, size)
        return addr
    def alocWorstFit(self, size):#scans the whole free list and always picks the largest block available
        prev, curr = None, self.top
        worst, worstPrev = None, None
        maxDiff = -1
        while curr:
            if curr.length >= size:
                diff = curr.length - size
                if diff > maxDiff:
                    maxDiff = diff
                    worst, worstPrev = curr, prev
            prev, curr = curr, curr.move
        if not worst:
            return None
        addr, _ = self.spltANDaloc(worstPrev, worst, size)
        return addr
    def alocNextFit(self,size):#starts searching from where the last allocation ended keeps moving forward and wraps around to the start if needed
        if not self.top:
            return None
        if self.prevNF and self.prevNF.move:
            prev = self.prevNF
            curr = self.prevNF.move
        else:
            prev = None
            curr = self.top
        start_node = curr
        while True:
            if curr.length >= size:  # remembers the stopping point for next time
                addr, exact = self.spltANDaloc(prev, curr, size)
                self.prevNF = prev if exact else curr
                return addr
            prev = curr
            curr = curr.move
            if not curr:
                prev = None
                curr = self.top
            if curr == start_node:  # stops if it loops back to where it started
                break
        return None
    def free(self, begin,size):#puts the block back in order based on its starting address then merges with neighbors if they touch
        if size <= 0:
            return
        new_node = Node(begin, size)
        prev, curr = None, self.top
        while curr and curr.begin < begin:
            prev, curr = curr, curr.move
        if prev:
            prev.move = new_node
        else:
            self.top = new_node
        new_node.move = curr
        if new_node.move and (
                new_node.begin + new_node.length == new_node.move.begin):#merges with the next block if they sit right next to each other
            if self.prevNF == new_node.move:
                self.prevNF = new_node
            new_node.length += new_node.move.length
            new_node.move = new_node.move.move
        if prev and (
                prev.begin + prev.length == new_node.begin):#merges with the previous block if they sit right next to each other
            if self.prevNF == new_node:
                self.prevNF = prev
            prev.length += new_node.length
            prev.move = new_node.move