class Solution:
    def lemonadeChange(self, bills: list[int]) -> bool:
        five = ten = 0  # bills in the till that can be given as change (20s never can)
        for b in bills:
            if b == 5:
                five += 1
            elif b == 10:
                if five == 0:
                    return False  # owe 5 and have no 5
                five -= 1
                ten += 1
            elif ten > 0 and five > 0:
                ten -= 1  # owe 15: spend the 10 first, since 5s are needed more often
                five -= 1
            elif five >= 3:
                five -= 3
            else:
                return False  # can't make 15
        return True
