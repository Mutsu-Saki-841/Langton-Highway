import ReplayWindows

/-! Finite hints. All necessary properties are proved in Guard.lean. -/
namespace Langton.Guard

def admit14 (x : Nat) : Bool :=
  if x < 7698 then
    if x < 3124 then
      if x < 1505 then
        if x < 834 then
          if x < 752 then
            if x < 579 then
              if x = 542 then true else false
            else
              if x < 719 then
                if x = 579 then true else false
              else
                if x = 719 then true else false
          else
            if x < 781 then
              if x = 752 then true else false
            else
              if x < 813 then
                if x = 781 then true else false
              else
                if x = 813 then true else false
        else
          if x < 1085 then
            if x < 865 then
              if x = 834 then true else false
            else
              if x < 976 then
                if x = 865 then true else false
              else
                if x = 976 then true else false
          else
            if x < 1159 then
              if x = 1085 then true else false
            else
              if x < 1438 then
                if x = 1159 then true else false
              else
                if x = 1438 then true else false
      else
        if x < 2170 then
          if x < 1669 then
            if x < 1562 then
              if x = 1505 then true else false
            else
              if x < 1627 then
                if x = 1562 then true else false
              else
                if x = 1627 then true else false
          else
            if x < 1731 then
              if x = 1669 then true else false
            else
              if x < 1953 then
                if x = 1731 then true else false
              else
                if x = 1953 then true else false
        else
          if x < 2923 then
            if x < 2319 then
              if x = 2170 then true else false
            else
              if x < 2876 then
                if x = 2319 then true else false
              else
                if x = 2876 then true else false
          else
            if x < 3010 then
              if x = 2923 then true else false
            else
              if x < 3122 then
                if x = 3010 then true else false
              else
                if x = 3122 then true else false
    else
      if x < 5753 then
        if x < 4231 then
          if x < 3462 then
            if x < 3254 then
              if x = 3124 then true else false
            else
              if x < 3339 then
                if x = 3254 then true else false
              else
                if x = 3339 then true else false
          else
            if x < 3888 then
              if x = 3462 then true else false
            else
              if x < 3906 then
                if x = 3888 then true else false
              else
                if x = 3906 then true else false
        else
          if x < 4340 then
            if x < 4275 then
              if x = 4231 then true else false
            else
              if x < 4284 then
                if x = 4275 then true else false
              else
                if x = 4284 then true else false
          else
            if x < 4638 then
              if x = 4340 then true else false
            else
              if x < 5659 then
                if x = 4638 then true else false
              else
                if x = 5659 then true else false
      else
        if x < 6252 then
          if x < 6241 then
            if x < 5846 then
              if x = 5753 then true else false
            else
              if x < 6020 then
                if x = 5846 then true else false
              else
                if x = 6020 then true else false
          else
            if x < 6245 then
              if x = 6241 then true else false
            else
              if x < 6248 then
                if x = 6245 then true else false
              else
                if x = 6248 then true else false
        else
          if x < 6679 then
            if x < 6509 then
              if x = 6252 then true else false
            else
              if x < 6630 then
                if x = 6509 then true else false
              else
                if x = 6630 then true else false
          else
            if x < 6924 then
              if x < 6851 then
                if x = 6679 then true else false
              else
                if x = 6851 then true else false
            else
              if x < 7000 then
                if x = 6924 then true else false
              else
                if x = 7000 then true else false
  else
    if x < 11617 then
      if x < 8680 then
        if x < 8551 then
          if x < 7813 then
            if x < 7777 then
              if x = 7698 then true else false
            else
              if x < 7812 then
                if x = 7777 then true else false
              else
                if x = 7812 then true else false
          else
            if x < 8463 then
              if x = 7813 then true else false
            else
              if x < 8481 then
                if x = 8463 then true else false
              else
                if x = 8481 then true else false
        else
          if x < 8598 then
            if x < 8568 then
              if x = 8551 then true else false
            else
              if x < 8582 then
                if x = 8568 then true else false
              else
                if x = 8582 then true else false
          else
            if x < 8609 then
              if x = 8598 then true else false
            else
              if x < 8624 then
                if x = 8609 then true else false
              else
                if x = 8624 then true else false
      else
        if x < 10329 then
          if x < 9753 then
            if x < 9277 then
              if x = 8680 then true else false
            else
              if x < 9653 then
                if x = 9277 then true else false
              else
                if x = 9653 then true else false
          else
            if x < 10136 then
              if x = 9753 then true else false
            else
              if x < 10307 then
                if x = 10136 then true else false
              else
                if x = 10307 then true else false
        else
          if x < 11312 then
            if x < 10334 then
              if x = 10329 then true else false
            else
              if x < 11021 then
                if x = 10334 then true else false
              else
                if x = 11021 then true else false
          else
            if x < 11318 then
              if x = 11312 then true else false
            else
              if x < 11507 then
                if x = 11318 then true else false
              else
                if x = 11507 then true else false
    else
      if x < 13356 then
        if x < 12496 then
          if x < 12432 then
            if x < 11692 then
              if x = 11617 then true else false
            else
              if x < 12041 then
                if x = 11692 then true else false
              else
                if x = 12041 then true else false
          else
            if x < 12483 then
              if x = 12432 then true else false
            else
              if x < 12491 then
                if x = 12483 then true else false
              else
                if x = 12491 then true else false
        else
          if x < 13068 then
            if x < 12504 then
              if x = 12496 then true else false
            else
              if x < 13018 then
                if x = 12504 then true else false
              else
                if x = 13018 then true else false
          else
            if x < 13260 then
              if x = 13068 then true else false
            else
              if x < 13345 then
                if x = 13260 then true else false
              else
                if x = 13345 then true else false
      else
        if x < 14726 then
          if x < 13848 then
            if x < 13359 then
              if x = 13356 then true else false
            else
              if x < 13702 then
                if x = 13359 then true else false
              else
                if x = 13702 then true else false
          else
            if x < 14000 then
              if x = 13848 then true else false
            else
              if x < 14408 then
                if x = 14000 then true else false
              else
                if x = 14408 then true else false
        else
          if x < 15396 then
            if x < 14864 then
              if x = 14726 then true else false
            else
              if x < 14870 then
                if x = 14864 then true else false
              else
                if x = 14870 then true else false
          else
            if x < 15624 then
              if x < 15555 then
                if x = 15396 then true else false
              else
                if x = 15555 then true else false
            else
              if x < 15627 then
                if x = 15624 then true else false
              else
                if x = 15627 then true else false

def phase (x : Nat) : Nat :=
  if x < 443149 then
    if x < 199862 then
      if x < 96328 then
        if x < 53436 then
          if x < 48164 then
            if x < 37108 then
              if x = 34721 then 55 else 104
            else
              if x < 46028 then
                if x = 37108 then 37 else 104
              else
                if x = 46028 then 70 else 104
          else
            if x < 49986 then
              if x = 48164 then 27 else 104
            else
              if x < 52075 then
                if x = 49986 then 13 else 104
              else
                if x = 52075 then 88 else 104
        else
          if x < 62508 then
            if x < 55393 then
              if x = 53436 then 19 else 104
            else
              if x < 62497 then
                if x = 55393 then 4 else 104
              else
                if x = 62497 then 45 else 104
          else
            if x < 74216 then
              if x < 69442 then
                if x = 62508 then 60 else 104
              else
                if x = 69442 then 56 else 104
            else
              if x < 92056 then
                if x = 74216 then 38 else 104
              else
                if x = 92056 then 71 else 104
      else
        if x < 125017 then
          if x < 106872 then
            if x < 99973 then
              if x = 96328 then 28 else 104
            else
              if x < 104150 then
                if x = 99973 then 14 else 104
              else
                if x = 104150 then 89 else 104
          else
            if x < 110787 then
              if x = 106872 then 20 else 104
            else
              if x < 124995 then
                if x = 110787 then 5 else 104
              else
                if x = 124995 then 46 else 104
        else
          if x < 148432 then
            if x < 138884 then
              if x = 125017 then 61 else 104
            else
              if x < 138885 then
                if x = 138884 then 42 else 104
              else
                if x = 138885 then 57 else 104
          else
            if x < 187075 then
              if x < 184112 then
                if x = 148432 then 39 else 104
              else
                if x = 184112 then 72 else 104
            else
              if x < 192656 then
                if x = 187075 then 94 else 104
              else
                if x = 192656 then 29 else 104
    else
      if x < 296865 then
        if x < 249991 then
          if x < 213744 then
            if x < 199947 then
              if x = 199862 then 84 else 104
            else
              if x < 208300 then
                if x = 199947 then 15 else 104
              else
                if x = 208300 then 90 else 104
          else
            if x < 221574 then
              if x = 213744 then 21 else 104
            else
              if x < 248882 then
                if x = 221574 then 6 else 104
              else
                if x = 248882 then 78 else 104
        else
          if x < 273651 then
            if x < 250035 then
              if x = 249991 then 47 else 104
            else
              if x < 270824 then
                if x = 250035 then 62 else 104
              else
                if x = 270824 then 53 else 104
          else
            if x < 277768 then
              if x < 274185 then
                if x = 273651 then 68 else 104
              else
                if x = 274185 then 25 else 104
            else
              if x < 277771 then
                if x = 277768 then 43 else 104
              else
                if x = 277771 then 58 else 104
      else
        if x < 399725 then
          if x < 374150 then
            if x < 362179 then
              if x = 296865 then 40 else 104
            else
              if x < 368225 then
                if x = 362179 then 103 else 104
              else
                if x = 368225 then 73 else 104
          else
            if x < 385313 then
              if x = 374150 then 95 else 104
            else
              if x < 399464 then
                if x = 385313 then 30 else 104
              else
                if x = 399464 then 10 else 104
        else
          if x < 416600 then
            if x < 399895 then
              if x = 399725 then 85 else 104
            else
              if x < 400140 then
                if x = 399895 then 16 else 104
              else
                if x = 400140 then 1 else 104
          else
            if x < 427489 then
              if x < 424326 then
                if x = 416600 then 91 else 104
              else
                if x = 424326 then 75 else 104
            else
              if x < 438488 then
                if x = 427489 then 22 else 104
              else
                if x = 438488 then 100 else 104
  else
    if x < 736451 then
      if x < 551984 then
        if x < 541648 then
          if x < 497765 then
            if x < 448027 then
              if x = 443149 then 7 else 104
            else
              if x < 492679 then
                if x = 448027 then 97 else 104
              else
                if x = 492679 then 32 else 104
          else
            if x < 499983 then
              if x = 497765 then 79 else 104
            else
              if x < 500071 then
                if x = 499983 then 48 else 104
              else
                if x = 500071 then 63 else 104
        else
          if x < 548370 then
            if x < 542842 then
              if x = 541648 then 54 else 104
            else
              if x < 547302 then
                if x = 542842 then 36 else 104
              else
                if x = 547302 then 69 else 104
          else
            if x < 550325 then
              if x < 549281 then
                if x = 548370 then 26 else 104
              else
                if x = 549281 then 12 else 104
            else
              if x < 551006 then
                if x = 550325 then 87 else 104
              else
                if x = 551006 then 18 else 104
      else
        if x < 648729 then
          if x < 593730 then
            if x < 555536 then
              if x = 551984 then 3 else 104
            else
              if x < 555542 then
                if x = 555536 then 44 else 104
              else
                if x = 555542 then 59 else 104
          else
            if x < 617825 then
              if x = 593730 then 41 else 104
            else
              if x < 624219 then
                if x = 617825 then 93 else 104
              else
                if x = 624219 then 83 else 104
        else
          if x < 661380 then
            if x < 659700 then
              if x = 648729 then 77 else 104
            else
              if x < 661113 then
                if x = 659700 then 52 else 104
              else
                if x = 661113 then 67 else 104
          else
            if x < 724020 then
              if x < 705377 then
                if x = 661380 then 24 else 104
              else
                if x = 705377 then 102 else 104
            else
              if x < 724358 then
                if x = 724020 then 9 else 104
              else
                if x = 724358 then 0 else 104
    else
      if x < 854844 then
        if x < 799450 then
          if x < 770627 then
            if x < 743532 then
              if x = 736451 then 74 else 104
            else
              if x < 748301 then
                if x = 743532 then 99 else 104
              else
                if x = 748301 then 96 else 104
          else
            if x < 795709 then
              if x = 770627 then 31 else 104
            else
              if x < 798928 then
                if x = 795709 then 35 else 104
              else
                if x = 798928 then 11 else 104
        else
          if x < 833200 then
            if x < 799791 then
              if x = 799450 then 86 else 104
            else
              if x < 800280 then
                if x = 799791 then 17 else 104
              else
                if x = 800280 then 2 else 104
          else
            if x < 848652 then
              if x < 836397 then
                if x = 833200 then 92 else 104
              else
                if x = 836397 then 82 else 104
            else
              if x < 854138 then
                if x = 848652 then 76 else 104
              else
                if x = 854138 then 51 else 104
      else
        if x < 942486 then
          if x < 886298 then
            if x < 854978 then
              if x = 854844 then 66 else 104
            else
              if x < 876976 then
                if x = 854978 then 23 else 104
              else
                if x = 876976 then 101 else 104
          else
            if x < 896054 then
              if x = 886298 then 8 else 104
            else
              if x < 922142 then
                if x = 896054 then 98 else 104
              else
                if x = 922142 then 34 else 104
        else
          if x < 985359 then
            if x < 951357 then
              if x = 942486 then 81 else 104
            else
              if x < 951710 then
                if x = 951357 then 50 else 104
              else
                if x = 951710 then 65 else 104
          else
            if x < 999966 then
              if x < 995531 then
                if x = 985359 then 33 else 104
              else
                if x = 995531 then 80 else 104
            else
              if x < 1000143 then
                if x = 999966 then 49 else 104
              else
                if x = 1000143 then 64 else 104

def exceptional : List Nat := [138884, 1187461]

def impossible : List (Nat × Nat × Nat) :=
  [(0x21e843d087a10f421e843d0, 0, 60),
   (0x21e843d087a10f421e859e6, 40, 80),
   (0x21e843d087a10f42cf30cb6, 25, 65),
   (0x21e843d087a1679865b586c, 10, 50),
   (0x21e843d0b3cc32dac361868, 0, 64),
   (0x121e859e6196d61b0c342f09, 0, 92)]

end Langton.Guard
