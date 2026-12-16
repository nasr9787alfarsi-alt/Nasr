%% build_distance_relay_model.m
% EGEL4110 Practical Quiz - Impedance-based distance relay (Zone 1, instantaneous)
% protecting a 3-phase transmission line (10 + j20 ohm/phase) feeding an R-L load.
% Supply 11 kV (L-L), 50 Hz.  Library: Simscape Electrical > Specialized Power Systems.
%
% Run this file in MATLAB. It creates and opens 'Distance_Relay_Zone1.slx'
% (same blocks/values as 2_simulink_block_diagram.png). Then press Run.
% If a mask parameter name differs in your MATLAB release, the script prints a
% warning with the block's real parameter names: set that value by hand in the dialog.

clear; clc;
mdl = 'Distance_Relay_Zone1';
if bdIsLoaded(mdl), close_system(mdl, 0); end
if exist([mdl '.slx'], 'file'), delete([mdl '.slx']); end
new_system(mdl); open_system(mdl);
load_system('powerlib');

%% ---------------- Calculated parameters ----------------
f     = 50;  w = 2*pi*f;
VLL   = 11e3;                     % supply line-line rms (V)
ZL    = 10 + 1j*20;               % total line impedance per phase (ohm)
Rl    = real(ZL);  Ll = imag(ZL)/w;          % 10 ohm, 63.66 mH
Zset  = 0.8*abs(ZL);              % Zone-1 reach = 17.889 ohm
P     = 2.4e6;  Q = 1.8e6;        % R-L load: 3 MVA, pf 0.8 lagging (assumed)
xF    = 0.5;                      % fault location (fraction of line) -> 50 %
tF    = 0.1;                      % fault inception time (s)
Ts    = 50e-6;                    % discrete sample time
fprintf('Zset = %.3f ohm, Line L = %.4f H, section L = %.4f H\n', Zset, Ll, xF*Ll);

set_param(mdl, 'StopTime', '0.25', 'SolverType', 'Fixed-step', ...
    'Solver', 'FixedStepDiscrete', 'FixedStep', num2str(Ts));

%% ---------------- Add blocks ----------------
L = @(name) libpath(name);     % finds the block inside powerlib for any release

add_block(L('powergui'), [mdl '/powergui'], 'Position', [30 330 110 380]);
sp([mdl '/powergui'], 'SimulationMode', 'Discrete');
sp([mdl '/powergui'], 'SampleTime', num2str(Ts));

src = [mdl '/Three-Phase Source'];
add_block(L('Three-Phase Source'), src, 'Position', [40 80 100 160]);
sp(src, 'Voltage', num2str(VLL)); sp(src, 'PhaseAngle', '0'); sp(src, 'Frequency', num2str(f));
sp(src, 'InternalConnection', 'Yg'); sp(src, 'SpecifyImpedance', 'off');
sp(src, 'Resistance', '0.01'); sp(src, 'Inductance', '1e-4');

brk = [mdl '/Three-Phase Breaker'];
add_block(L('Three-Phase Breaker'), brk, 'Position', [180 80 240 160]);
sp(brk, 'InitialState', 'closed'); sp(brk, 'SwitchA', 'on'); sp(brk, 'SwitchB', 'on'); sp(brk, 'SwitchC', 'on');
sp(brk, 'External', 'on'); sp(brk, 'BreakerResistance', '0.001');
sp(brk, 'SnubberResistance', '1e6'); sp(brk, 'SnubberCapacitance', 'inf');

vi = [mdl '/B1'];
add_block(L('Three-Phase V-I Measurement'), vi, 'Position', [320 80 380 160]);
sp(vi, 'VoltageMeasurement', 'phase-to-ground'); sp(vi, 'CurrentMeasurement', 'yes');

ln1 = [mdl '/Line Section 1'];
add_block(L('Three-Phase Series RLC Branch'), ln1, 'Position', [450 80 510 160]);
sp(ln1, 'BranchType', 'RL'); sp(ln1, 'Resistance', num2str(xF*Rl)); sp(ln1, 'Inductance', num2str(xF*Ll));

ln2 = [mdl '/Line Section 2'];
add_block(L('Three-Phase Series RLC Branch'), ln2, 'Position', [640 80 700 160]);
sp(ln2, 'BranchType', 'RL'); sp(ln2, 'Resistance', num2str((1-xF)*Rl)); sp(ln2, 'Inductance', num2str((1-xF)*Ll));

flt = [mdl '/Three-Phase Fault'];
add_block(L('Three-Phase Fault'), flt, 'Position', [545 220 605 280]);
sp(flt, 'FaultA', 'on'); sp(flt, 'FaultB', 'on'); sp(flt, 'FaultC', 'on'); sp(flt, 'GroundFault', 'on');
sp(flt, 'External', 'off'); sp(flt, 'InitialStates', '0'); sp(flt, 'SwitchTimes', sprintf('[%g]', tF));
sp(flt, 'FaultResistance', '0.001'); sp(flt, 'GroundResistance', '0.001');

ld = [mdl '/Three-Phase Series RLC Load'];
add_block(L('Three-Phase Series RLC Load'), ld, 'Position', [800 80 860 160]);
sp(ld, 'Configuration', 'Y (grounded)'); sp(ld, 'NominalVoltage', num2str(VLL));
sp(ld, 'NominalFrequency', num2str(f)); sp(ld, 'ActivePower', num2str(P));
sp(ld, 'InductivePower', num2str(Q)); sp(ld, 'CapacitivePower', '0');

seqV = [mdl '/Seq Analyzer V'];  seqI = [mdl '/Seq Analyzer I'];
seqLib = firstFound({'Three-Phase Sequence Analyzer', 'Sequence Analyzer'});
add_block(seqLib, seqV, 'Position', [420 260 500 310]);
add_block(seqLib, seqI, 'Position', [420 360 500 410]);
for b = {seqV, seqI}
    sp(b{1}, 'Freq', num2str(f)); sp(b{1}, 'n', '1'); sp(b{1}, 'Sequence', 'Positive');
end

% ---- Relay (MATLAB Function) ----
rly = [mdl '/Distance_Relay'];
add_block('simulink/User-Defined Functions/MATLAB Function', rly, 'Position', [600 300 720 480]);
code = sprintf([ ...
 'function [Zmag,Zang,Zone,Trip] = Distance_Relay(Vmag,Vang,Imag,Iang,Zset,t)\n' ...
 '%% Zone-1 impedance (distance) relay, instantaneous, latched trip\n' ...
 'persistent latch Zt\n' ...
 'if isempty(latch), latch = 0; Zt = complex(0); end\n' ...
 'Z = (Vmag/max(Imag,1e-6))*exp(1j*(Vang-Iang)*pi/180);   %% apparent impedance V1/I1\n' ...
 'if latch == 0 && t > 0.04 && Imag > 1 && abs(Z) <= Zset\n' ...
 '    latch = 1; Zt = Z;          %% fault inside Zone 1 -> trip with no delay\n' ...
 'end\n' ...
 'if latch, Z = Zt; end            %% hold impedance seen at trip instant\n' ...
 'Zmag = abs(Z); Zang = angle(Z)*180/pi; Zone = latch; Trip = latch;\n']);
ch = find(sfroot, '-isa', 'Stateflow.EMChart', 'Path', rly);
ch.Script = code;

add_block('simulink/Sources/Constant', [mdl '/Zset'], 'Value', sprintf('%.4f', Zset), 'Position', [500 440 560 465]);
add_block('simulink/Sources/Clock', [mdl '/Clock'], 'Position', [510 480 540 505]);

names = {'Zmag', 'Zang', 'Zone', 'Trip'};
for k = 1:4
    add_block('simulink/Sinks/Display', [mdl '/Display ' names{k}], 'Position', [800 290+50*(k-1) 880 320+50*(k-1)]);
end
add_block('simulink/Logic and Bit Operations/Logical Operator', [mdl '/NOT'], 'Operator', 'NOT', 'Position', [800 520 830 550]);
add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/Convert'], 'OutDataTypeStr', 'double', 'Position', [870 520 930 550]);

tags = {'Vabc', 'Iabc', 'Zmag', 'Trip'};
for k = 1:4
    add_block('simulink/Signal Routing/Goto', [mdl '/Goto ' tags{k}], 'GotoTag', tags{k}, 'Position', [950 600+40*(k-1) 1010 625+40*(k-1)]);
    add_block('simulink/Signal Routing/From', [mdl '/From ' tags{k}], 'GotoTag', tags{k}, 'Position', [40 450+40*(k-1) 100 475+40*(k-1)]);
end
add_block('simulink/Sinks/Scope', [mdl '/Scope'], 'NumInputPorts', '4', 'Position', [170 450 230 590]);

%% ---------------- Physical connections (A, B, C) ----------------
pc = @(b) physPorts(b);
s = pc(src); b = pc(brk); m = pc(vi); l1 = pc(ln1); l2 = pc(ln2); fp = pc(flt); lp = pc(ld);
for k = 1:3
    add_line(mdl, s.R(k),  b.L(k));
    add_line(mdl, b.R(k),  m.L(k));
    add_line(mdl, m.R(k),  l1.L(k));
    add_line(mdl, l1.R(k), l2.L(k));
    add_line(mdl, l1.R(k), fp.all(k));      % fault at 50 % point (junction of the 2 sections)
    add_line(mdl, l2.R(k), lp.all(k));
end

%% ---------------- Signal connections ----------------
al = @(a, bb) add_line(mdl, a, bb, 'autorouting', 'on');
al('B1/1', 'Seq Analyzer V/1');            % Vabc
al('B1/2', 'Seq Analyzer I/1');            % Iabc
al('B1/1', 'Goto Vabc/1');  al('B1/2', 'Goto Iabc/1');
al('Seq Analyzer V/1', 'Distance_Relay/1');  % Vmag
al('Seq Analyzer V/2', 'Distance_Relay/2');  % Vang
al('Seq Analyzer I/1', 'Distance_Relay/3');  % Imag
al('Seq Analyzer I/2', 'Distance_Relay/4');  % Iang
al('Zset/1',  'Distance_Relay/5');
al('Clock/1', 'Distance_Relay/6');
for k = 1:4, al(sprintf('Distance_Relay/%d', k), ['Display ' names{k} '/1']); end
al('Distance_Relay/1', 'Goto Zmag/1');
al('Distance_Relay/4', 'Goto Trip/1');
al('Distance_Relay/4', 'NOT/1');
al('NOT/1', 'Convert/1');
bh = get_param(brk, 'PortHandles');
ch2 = get_param([mdl '/Convert'], 'PortHandles');
add_line(mdl, ch2.Outport(1), bh.Inport(1), 'autorouting', 'on');   % Trip -> NOT -> CB com
for k = 1:4, al(['From ' tags{k} '/1'], sprintf('Scope/%d', k)); end

save_system(mdl);
fprintf('\nModel %s.slx built. Press Run, then open the Scope and Displays.\n', mdl);
fprintf('Expected: Zmag ~ 61.2 ohm before fault; 11.18 ohm @ 63.4 deg after fault -> Trip = 1 at ~0.11 s.\n');

%% ================= helper functions =================
function p = libpath(name)
    hits = find_system('powerlib', 'LookUnderMasks', 'all', 'FollowLinks', 'on', 'Name', name);
    if isempty(hits), error('Block "%s" not found in powerlib.', name); end
    [~, i] = min(cellfun(@length, hits)); p = hits{i};
end

function p = firstFound(names)
    for k = 1:numel(names)
        hits = find_system('powerlib', 'LookUnderMasks', 'all', 'FollowLinks', 'on', 'Name', names{k});
        if ~isempty(hits), [~, i] = min(cellfun(@length, hits)); p = hits{i}; return; end
    end
    error('Sequence Analyzer block not found: add it manually from Specialized Power Systems > Measurements.');
end

function sp(blk, prm, val)
    try
        set_param(blk, prm, val);
    catch
        dp = get_param(blk, 'DialogParameters');
        warning('Could not set "%s" on %s. Set it manually to %s.\nAvailable parameters: %s', ...
            prm, blk, val, strjoin(fieldnames(dp)', ', '));
    end
end

function s = physPorts(blk)
    ph = get_param(blk, 'PortHandles');
    s.L = ph.LConn; s.R = ph.RConn; s.all = [ph.LConn ph.RConn];
end
