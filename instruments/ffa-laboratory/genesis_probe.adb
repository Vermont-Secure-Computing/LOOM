with Ada.Text_IO; use Ada.Text_IO;
with Ada.Integer_Text_IO;
with FFA_IO; use FFA_IO;
with FZ_Arith; use FZ_Arith;
with FZ_Type; use FZ_Type;
with Word_Ops; use Word_Ops;
with Words; use Words;

procedure Genesis_Probe is
   package Word_IO is new Ada.Text_IO.Modular_IO (Word);

   Width : Integer;

   procedure Read_Words (Value : out FZ) is
   begin
      for I in Value'Range loop
         Word_IO.Get (Value (I));
      end loop;
   end Read_Words;

   procedure Emit (Value : FZ; Flag : WBool) is
   begin
      Dump (Value);
      Put_Line (WBool'Image (Flag));
   end Emit;
begin
   while not End_Of_File loop
      Ada.Integer_Text_IO.Get (Width);
      declare
         X, Y, Result : FZ (1 .. Word_Index (Width));
         Flag : WBool;
         A, B : Word;
      begin
         Read_Words (X);
         Read_Words (Y);
         Skip_Line;
         FZ_Add (X, Y, Result, Flag);
         Emit (Result, Flag);
         FZ_Sub (X, Y, Result, Flag);
         Emit (Result, Flag);

         A := X (1);
         B := Y (1);
         Dump (W_Mux (A, B, 0));
         Put (" ");
         Dump (W_Mux (A, B, 1));
         W_Swap (A, B);
         Put (" ");
         Dump (A);
         Put (" ");
         Dump (B);
         New_Line;
      end;
   end loop;
end Genesis_Probe;
