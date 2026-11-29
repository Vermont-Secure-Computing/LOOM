with Ada.Command_Line; use Ada.Command_Line;
with Ada.Streams; use Ada.Streams;
with Ada.Streams.Stream_IO;
with Ada.Text_IO; use Ada.Text_IO;
with Interfaces; use Interfaces;
procedure Keccak is
   type Lanes is array (Natural range 0 .. 24) of Unsigned_64;
   type Columns is array (Natural range 0 .. 4) of Unsigned_64;
   RC : constant array (Natural range 0 .. 23) of Unsigned_64 :=
     (16#1#,16#8082#,16#800000000000808A#,16#8000000080008000#,
      16#808B#,16#80000001#,16#8000000080008081#,16#8000000000008009#,
      16#8A#,16#88#,16#80008009#,16#8000000A#,
      16#8000808B#,16#800000000000008B#,16#8000000000008089#,16#8000000000008003#,
      16#8000000000008002#,16#8000000000000080#,16#800A#,16#800000008000000A#,
      16#8000000080008081#,16#8000000000008080#,16#80000001#,16#8000000080008008#);
   R : constant array (Natural range 0 .. 24) of Natural :=
     (0,1,62,28,27,36,44,6,55,20,3,10,43,25,39,41,45,15,21,8,18,2,61,56,14);
   S : Lanes := (others => 0);
   procedure Permute is
      C,D : Columns;
      B : Lanes;
   begin
      for Round in RC'Range loop
         for X in 0 .. 4 loop
            C(X) := S(X) xor S(X+5) xor S(X+10) xor S(X+15) xor S(X+20);
         end loop;
         for X in 0 .. 4 loop
            D(X) := C((X+4) mod 5) xor Rotate_Left(C((X+1) mod 5),1);
         end loop;
         for Y in 0 .. 4 loop
            for X in 0 .. 4 loop
               B(Y+5*((2*X+3*Y) mod 5)) := Rotate_Left(S(X+5*Y) xor D(X),R(X+5*Y));
            end loop;
         end loop;
         for Y in 0 .. 4 loop
            for X in 0 .. 4 loop
               S(X+5*Y) := B(X+5*Y) xor ((not B((X+1) mod 5+5*Y)) and B((X+2) mod 5+5*Y));
            end loop;
         end loop;
         S(0) := S(0) xor RC(Round);
      end loop;
   end Permute;
   procedure Inject (P : Natural; V : Unsigned_64) is
   begin
      S(P/8) := S(P/8) xor Shift_Left(V,8*(P mod 8));
   end Inject;
   package IO renames Ada.Streams.Stream_IO;
   F : IO.File_Type;
   Buf : Stream_Element_Array(1 .. 4096);
   Last : Stream_Element_Offset;
   P : Natural := 0;
   V : Natural;
   Hex : constant String := "0123456789abcdef";
begin
   if Argument_Count /= 1 then
      Put_Line(Standard_Error,"usage: keccak FILE"); Set_Exit_Status(Failure); return;
   end if;
   IO.Open(F,IO.In_File,Argument(1));
   while not IO.End_Of_File(F) loop
      IO.Read(F,Buf,Last);
      for I in Buf'First .. Last loop
         Inject(P,Unsigned_64(Buf(I))); P := P+1;
         if P = 168 then Permute; P := 0; end if;
      end loop;
   end loop;
   IO.Close(F);
   Inject(P,1); Inject(167,128); Permute;
   for I in 0 .. 63 loop
      V := Natural(Shift_Right(S(I/8),8*(I mod 8)) and 255);
      Put(Hex(V/16+1)); Put(Hex(V mod 16+1));
   end loop;
   New_Line;
end Keccak;
